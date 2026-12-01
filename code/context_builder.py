from context_class import MessageContext


def _flag(value):
    """Render a 0/1 event flag, or "Unknown" when there is no event row for the message."""
    return "Unknown" if value is None else str(bool(value))


def build_context(row, content_text, data, session_decisions, max_history=5):
    sender_id = row["sender_user_id"]
    recipient_id = row ["user_id"]

    #TODO - "Check if in DND window"

    recipient_info = data["users_by_id"].get(recipient_id, {})
    recipientName = recipient_info.get("name", "Unknown")
    recipientMessagesOpened = recipient_info.get("messages_opened_30d", "Unknown")
    recipientMessagesReplied = recipient_info.get("messages_replied_30d", "Unknown")
    recipientMessagesDismissed = recipient_info.get("notifications_dismissed_30d", "Unknown")
    recipientMessagesReported = recipient_info.get("messages_reported_30d", "Unknown")

    recipient_summary = f"Name: {recipientName}, Messages Opened (30d): {recipientMessagesOpened}, Messages Replied (30d): {recipientMessagesReplied}, Messages Dismissed (30d): {recipientMessagesDismissed}, Messages Reported (30d): {recipientMessagesReported}"

    sender_info = data["users_by_id"].get(sender_id, {})
    senderName = sender_info.get("name", "Unknown")
    senderMessagesOpened = sender_info.get("messages_opened_30d", "Unknown")
    senderMessagesReplied = sender_info.get("messages_replied_30d", "Unknown")
    senderMessagesDismissed = sender_info.get("notifications_dismissed_30d", "Unknown")
    senderMessagesReported = sender_info.get("messages_reported_30d", "Unknown")
    sender_summary = f"Name: {senderName}, Messages Opened (30d): {senderMessagesOpened}, Messages Replied (30d): {senderMessagesReplied}, Messages Dismissed (30d): {senderMessagesDismissed}, Messages Reported (30d): {senderMessagesReported}"


    conv_type = row["conversation_type"]
    if conv_type == "business":
        business = data["business_by_id"].get(row["business_id"], {})

        domain_mismatch = (
            business.get("official_domain") is not None
            and business.get("domain_used_by_sender") is not None
            and business.get("official_domain") != business.get("domain_used_by_sender")
        )

        conv_summary = (
            f"Business sender: {business.get('display_name', 'unknown')} "
            f"({business.get('category', 'uncategorized')}), "
            f"verified={bool(business.get('verified', 0))}, "
            f"account age={business.get('account_age_days', 'unknown')} days, "
            f"reports in last 30d={business.get('user_reports_30d', 'unknown')}, "
            f"sending domain age={business.get('domain_used_by_sender_age_days', 'unknown')} days"
        )
        if domain_mismatch:
            conv_summary += (
                f" — WARNING: sending domain '{business.get('domain_used_by_sender')}' "
                f"does not match official domain '{business.get('official_domain')}'"
            )
        history_key = row["business_id"]

    elif conv_type == "group":
        group = data["groups_by_id"].get(row["group_id"], {})
        member_count = len(data["members_by_group"].get(row["group_id"], []))
        conv_summary = f"Group: {group.get('name', 'unknown')} ({member_count} members)"
        history_key = sender_id

    else:
        conv_summary = "personal"
        history_key = sender_id



    message_history = data["history_by_sender"].get(history_key, [])[-max_history:]
    msg_summaries = []
    for msg in message_history:
        msgtxt = msg.get("message_text", "No text available")
        response = data["events_by_message_id"].get(msg.get("message_id"), {})
        msgopened = response.get("message_opened")
        msgreplied = response.get("message_replied")
        msgdismissed = response.get("notification_dismissed")
        muted = response.get("muted_after_message")
        msgreported = response.get("message_reported")
        msgsummary = f"""Message: {msgtxt}, 
        Opened: {_flag(msgopened)}, 
        Replied: {_flag(msgreplied)}, 
        Dismissed: {_flag(msgdismissed)}, 
        Muted: {_flag(muted)}, 
        Reported: {_flag(msgreported)}"""
        msg_summaries.append(msgsummary)

    msg_summaries_str = "\n".join(msg_summaries)

    prior = session_decisions.get(history_key, [])
    session_summary = (
        "; ".join(f"{d.action} ({d.message_type})" for d in prior[-3:])
        if prior else "none yet this run"
    )

    return MessageContext(
        content_text=content_text,
        recipient_summary=recipient_summary,
        sender_summary=sender_summary,
        conv_summary=conv_summary,
        history_summary=msg_summaries_str,
        session_summary=session_summary
    )



