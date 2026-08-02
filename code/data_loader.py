# data_loader.py
import pandas as pd
from config import DATASET_DIR

def load_all():
    users_df = pd.read_csv(DATASET_DIR / "users.csv")
    groups_df = pd.read_csv(DATASET_DIR / "groups.csv")
    group_members_df = pd.read_csv(DATASET_DIR / "group_members.csv")
    business_df = pd.read_csv(DATASET_DIR / "business_accounts.csv")
    user_business_history_df = pd.read_csv(DATASET_DIR / "user_business_history.csv")
    message_history_df = pd.read_csv(DATASET_DIR / "message_history.csv")
    message_events_df = pd.read_csv(DATASET_DIR / "message_events.csv")
    images_df = pd.read_csv(DATASET_DIR / "images.csv")
    voice_notes_df = pd.read_csv(DATASET_DIR / "voice_notes.csv")
    images_by_id = images_df.set_index("image_id").to_dict(orient="index")

    images_by_id = images_df.set_index("image_id").to_dict(orient="index")
    voice_notes_by_id = voice_notes_df.set_index("voice_note_id").to_dict(orient="index")
    users_by_id = users_df.set_index("user_id").to_dict(orient="index")
    groups_by_id = groups_df.set_index("group_id").to_dict(orient="index")
    members_by_group = group_members_df.groupby("group_id")["user_id"].apply(list).to_dict()
    business_by_id = business_df.set_index("business_id").to_dict(orient="index")

    message_history_df["history_key"] = message_history_df["business_id"].combine_first(
        message_history_df["sender_user_id"]
    )

    message_history_df = message_history_df.sort_values("created_at")
    history_by_sender = {
        key: group.to_dict(orient="records")
        for key, group in message_history_df.groupby("history_key")
    }

    events_by_message_id = message_events_df.set_index("message_id").to_dict(orient="index")
    images_by_id = images_df.set_index("image_id").to_dict(orient="index")         
    voice_notes_by_id = voice_notes_df.set_index("voice_note_id").to_dict(orient="index") 

    return {
        "users_by_id": users_by_id,
        "groups_by_id": groups_by_id,
        "members_by_group": members_by_group,
        "business_by_id": business_by_id,
        "history_by_sender": history_by_sender,
        "events_by_message_id": events_by_message_id,
        "images_by_id": images_by_id,
        "voice_notes_by_id": voice_notes_by_id,
        "user_business_history_df": user_business_history_df,
        "images_by_id": images_by_id,
        "voice_notes_by_id": voice_notes_by_id,
    }
