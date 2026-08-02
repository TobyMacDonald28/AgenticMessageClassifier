
from dotenv import load_dotenv
import pandas as pd
import os
from groq import Groq
from media import get_text
from context_builder import build_context
from data_loader import load_all
from decision import decide, Decision
from config import DATASET_DIR

load_dotenv()

client = Groq(
    api_key=os.environ["GROQ_API_KEY"]
)

data = load_all()  
session_decisions = {}


df = pd.read_csv("dataset/messages.csv")

results = []

for _, row in df.iterrows():
    print (f"Processing message {row['message_id']}...")
    content_text = get_text(row, client, data)
    context_obj = build_context(row, content_text, data, session_decisions)

    try:
        decision = decide(context_obj.to_prompt(), 1024)
    except Exception as e:
        print(f"failed on {row['message_id']}: {e}")
        decision = Decision(
            action="mute",
            message_type="unknown",
            reason=f"classification failed: {e}",
            confidence=0.0,
            evidence_message_ids=[],
        )

    history_key = row["business_id"] if row["conversation_type"] == "business" else row["sender_user_id"]
    session_decisions.setdefault(history_key, []).append(decision)
    print(f"Processed message {row['message_id']}: action={decision.action}, reason={decision.reason}, confidence={decision.confidence:.2f}")

    results.append({
        "message_id": row["message_id"],
        "action": decision.action,
        "message_type": decision.message_type,
        "reason": decision.reason,
        "confidence": decision.confidence,
        "evidence_message_ids": decision.evidence_message_ids,
    })

output_df = pd.DataFrame(results)

output_df["evidence_message_ids"] = output_df["evidence_message_ids"].apply(
    lambda ids: ",".join(ids) if ids else "none"
)

output_df = output_df[["message_id", "action", "message_type", "reason", "confidence", "evidence_message_ids"]]

output_df.to_csv(DATASET_DIR / "output.csv", index=False)