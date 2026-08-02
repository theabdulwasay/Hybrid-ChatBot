def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["knowledge_base_size"] > 0


def test_chat_creates_new_session(client):
    res = client.post("/api/v1/chat", json={"message": "hello"})
    assert res.status_code == 200
    body = res.json()
    assert body["session_id"]
    assert body["engine"] == "rule"


def test_chat_reuses_existing_session(client):
    first = client.post("/api/v1/chat", json={"message": "hi"}).json()
    second = client.post(
        "/api/v1/chat",
        json={"message": "thanks", "session_id": first["session_id"]},
    ).json()
    assert second["session_id"] == first["session_id"]


def test_chat_history_returns_messages(client):
    res = client.post("/api/v1/chat", json={"message": "hello there"})
    session_id = res.json()["session_id"]

    history = client.get(f"/api/v1/chat/history/{session_id}")
    assert history.status_code == 200
    messages = history.json()["messages"]
    assert len(messages) >= 2  # user message + bot reply
    assert messages[0]["role"] == "user"


def test_chat_history_404_for_unknown_session(client):
    res = client.get("/api/v1/chat/history/does-not-exist")
    assert res.status_code == 404


def test_knowledge_list_returns_seeded_entries(client):
    res = client.get("/api/v1/knowledge")
    assert res.status_code == 200
    assert len(res.json()) > 0


def test_knowledge_create_and_retrieve(client):
    create_res = client.post(
        "/api/v1/knowledge",
        json={"question": "What is the meaning of life", "answer": "42", "category": "fun"},
    )
    assert create_res.status_code == 201
    entry_id = create_res.json()["id"]

    get_res = client.get(f"/api/v1/knowledge/{entry_id}")
    assert get_res.status_code == 200
    assert get_res.json()["answer"] == "42"

    # New knowledge should be immediately queryable through chat
    chat_res = client.post("/api/v1/chat", json={"message": "What is the meaning of life"})
    assert chat_res.json()["engine"] == "retrieval"


def test_knowledge_update_and_delete(client):
    create_res = client.post(
        "/api/v1/knowledge",
        json={"question": "Temporary question", "answer": "Temporary answer"},
    )
    entry_id = create_res.json()["id"]

    update_res = client.put(f"/api/v1/knowledge/{entry_id}", json={"answer": "Updated answer"})
    assert update_res.status_code == 200
    assert update_res.json()["answer"] == "Updated answer"

    delete_res = client.delete(f"/api/v1/knowledge/{entry_id}")
    assert delete_res.status_code == 204

    get_res = client.get(f"/api/v1/knowledge/{entry_id}")
    assert get_res.status_code == 404


def test_invalid_chat_message_rejected(client):
    res = client.post("/api/v1/chat", json={"message": ""})
    assert res.status_code == 422
