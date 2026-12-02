def test_list_lessons(client):
    response = client.get("/api/lessons")
    assert response.status_code == 200
    lessons = response.json()["lessons"]
    assert len(lessons) >= 7
    ids = {item["id"] for item in lessons}
    assert "fractions" in ids
    assert "geometry" in ids
