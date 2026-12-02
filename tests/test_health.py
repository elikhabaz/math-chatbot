def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["ai_provider"] == "rule"


def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "دستیار" in response.text
