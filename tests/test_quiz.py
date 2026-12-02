def test_quiz_generate_and_submit(client):
    generated = client.post(
        "/api/quiz/generate",
        json={"topic": "arithmetic_add_sub", "count": 3},
    )
    assert generated.status_code == 200
    quiz = generated.json()
    assert quiz["quiz_id"] > 0
    assert len(quiz["questions"]) == 3
    assert "answer" not in quiz["questions"][0]

    answers = {str(item["id"]): "0" for item in quiz["questions"]}
    submitted = client.post(
        "/api/quiz/submit",
        json={"quiz_id": quiz["quiz_id"], "answers": answers},
    )
    assert submitted.status_code == 200
    result = submitted.json()
    assert result["total"] == 3
    assert 0 <= result["score"] <= 3
    assert "feedback" in result


def test_quiz_missing(client):
    response = client.post("/api/quiz/submit", json={"quiz_id": 9999, "answers": {}})
    assert response.status_code == 404
