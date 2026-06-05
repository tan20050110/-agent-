def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_conversation(client):
    resp = client.post("/api/v1/conversations", json={"title": "测试对话"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["code"] == 0
    assert data["data"]["title"] == "测试对话"
    assert "id" in data["data"]


def test_list_conversations(client):
    client.post("/api/v1/conversations", json={"title": "A"})
    client.post("/api/v1/conversations", json={"title": "B"})
    resp = client.get("/api/v1/conversations")
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 2


def test_delete_conversation(client):
    resp = client.post("/api/v1/conversations", json={"title": "待删除"})
    conv_id = resp.json()["data"]["id"]
    resp = client.delete(f"/api/v1/conversations/{conv_id}")
    assert resp.json()["code"] == 0

    resp = client.get(f"/api/v1/conversations/{conv_id}")
    assert resp.json()["code"] == -1


def test_send_message(client):
    conv = client.post("/api/v1/conversations", json={"title": "消息测试"})
    conv_id = conv.json()["data"]["id"]
    resp = client.post(f"/api/v1/conversations/{conv_id}/messages", json={"content": "你好"})
    assert resp.status_code == 200
    assert resp.json()["data"]["content"] == "你好"


def test_file_upload(client):
    resp = client.post(
        "/api/v1/files/upload",
        files={"file": ("test.txt", b"hello world", "text/plain")},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["filename"] == "test.txt"
    assert data["size"] == 11
