def test_chat_welcome_and_history(client):
    response = client.post(
        "/api/chat",
        json={"message": "سلام", "mode": "learn"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["conversation_id"] > 0
    assert "ریاضی" in data["reply"] or "سلام" in data["reply"]

    history = client.get(f"/api/chat/history?conversation_id={data['conversation_id']}")
    assert history.status_code == 200
    payload = history.json()
    assert len(payload["messages"]) >= 2


def test_chat_rejects_empty_message(client):
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_clear_history(client):
    created = client.post("/api/chat", json={"message": "جمع را توضیح بده", "mode": "learn"})
    conversation_id = created.json()["conversation_id"]
    deleted = client.delete(f"/api/chat/history?conversation_id={conversation_id}")
    assert deleted.status_code == 200
    missing = client.get(f"/api/chat/history?conversation_id={conversation_id}")
    assert missing.status_code == 404
