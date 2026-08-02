from dotenv import load_dotenv
import os
import pandas as pd
from groq import Groq

from media import get_text
from context_builder import build_context

from data_loader import load_all

load_dotenv()

client = Groq(
    api_key=os.environ["GROQ_API_KEY"]
)

data = load_all()  
session_decisions = {}

df = pd.read_csv("dataset/messages.csv")

#for _, row in df.iterrows():
#    text = get_text(row)
 #   context_obj = build_context(row, text, data, session_decisions)

row = df.iloc[0]
text = get_text(row, client, data)
context_obj = build_context(row, text, data, session_decisions)


response = client.chat.completions.create(
    model="llama-3.1-8b-instant",
    messages=[
        {
            "role": "system",
            "content": """
You are a WhatsApp message classifier.

Classify messages into exactly one category:
- notify: urgent or requires action
- digest: useful but can wait
- mute: spam, irrelevant, or no action needed

Return:
Category: <notify/digest/mute>
Reason: <one sentence>
"""
        },
        {
            "role": "user",
            "content": context_obj.to_prompt()
        }
    ],
    temperature=0.2
)

print("\nResult:")
print(response.choices[0].message.content)