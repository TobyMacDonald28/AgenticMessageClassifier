from dotenv import load_dotenv
import os
import pandas as pd
from groq import Groq
from pydantic import BaseModel, ConfigDict
from typing import Literal

load_dotenv()

client = Groq(
    api_key=os.environ["GROQ_API_KEY"]
)

class Decision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["notify", "digest", "mute"]
    message_type: str
    reason: str
    confidence: float
    evidence_message_ids: list[str]


def decide(context_prompt, token_usage):
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": "You are a WhatsApp message classifier. Base your decision on all the provided context and make sure to be cautious and thorough."},
            {"role": "user", "content": context_prompt},  
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "decision",
                "schema": Decision.model_json_schema(),
                "strict": True,
            },
        },
        reasoning_effort="low",  
        max_completion_tokens=1024,
        temperature=0.2,
    )

    decision = Decision.model_validate_json(response.choices[0].message.content)
    return decision