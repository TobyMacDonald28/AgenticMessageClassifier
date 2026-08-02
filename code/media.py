
import base64
from pathlib import Path
from config import DATASET_DIR, PROJECT_ROOT

def encode_image(image_path: str) -> str:
    full_path = PROJECT_ROOT / "dataset" / image_path 
    with open(full_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def get_media_path(id, media_type, data):
    if media_type == "image":
        return data["images_by_id"].get(id, {}).get("file_path", None)
    elif media_type == "voice_note":
        return data["voice_notes_by_id"].get(id, {}).get("file_path", None)


def get_text(row, client, data):
    
    if row["media_type"] == "image":
        img_b64 = encode_image(DATASET_DIR / get_media_path(row["media_id"], "image", data))
        completion = client.chat.completions.create(
            model="qwen/qwen3.6-27b",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Describe this WhatsApp image/poster's text content and visual context in 2-3 sentences."},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
                        },
                    ],
                }
            ],
            temperature=0.2,
        )
        return completion.choices[0].message.content
    
    elif row["media_type"] == "voice_note":
        voice_note_path = get_media_path(row["media_id"], "voice_note")
        if voice_note_path:
            full_path = PROJECT_ROOT / "dataset" / voice_note_path
            with open(full_path, "rb") as f:
                audio_bytes = f.read()
            completion = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_bytes,
                response_format="text",
            )
            return completion
    else:
        return row["message_text"]