
def save_investigation(
    client,
    user_id: str,
    result: dict,
    input_type: str,
    source_platform: str | None = None
):
    """Save an investigation for the authenticated user."""

    record = {
        "id": result["investigation_id"],
        "user_id": user_id,
        "input_type": input_type,
        "source_platform": source_platform,
        "status": result["status"],
        "risk_score": result["risk_score"],
        "risk_level": result["risk_level"],
        "summary": result["summary"],
        "result": result
    }

    response = (
        client.table("investigations")
        .insert(record)
        .execute()
    )

    return response.data[0] if response.data else None
