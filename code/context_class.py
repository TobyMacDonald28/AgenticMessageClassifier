from dataclasses import dataclass, field

@dataclass
class MessageContext:
    content_text: str
    recipient_summary: str
    sender_summary: str
    conv_summary: str
    history_summary: str
    session_summary: str

    def to_prompt(self) -> str:
        return f"""
Message content: {self.content_text}

Recipient: {self.recipient_summary}
{self.conv_summary}

Recent history:
{self.history_summary}

Decisions made on this sender earlier in this run: {self.session_summary}
""".strip()