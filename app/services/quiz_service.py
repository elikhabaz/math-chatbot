from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.models.entities import QuizSession
from app.services.math_service import (
    answers_match,
    generate_quiz,
    is_known_topic,
    topic_title,
)


def create_quiz(db: Session, topic: str, count: int = 5) -> tuple[QuizSession, list[dict]]:
    if not is_known_topic(topic):
        topic = "arithmetic_add_sub"
    exercises = generate_quiz(topic, count)
    payload = [
        {
            "id": index,
            "prompt": item.prompt,
            "answer": item.answer,
            "hint": item.hint,
            "explanation": item.explanation,
        }
        for index, item in enumerate(exercises, start=1)
    ]
    session = QuizSession(topic=topic, questions_json=json.dumps(payload, ensure_ascii=False))
    db.add(session)
    db.commit()
    db.refresh(session)
    public = [
        {"id": item["id"], "prompt": item["prompt"], "hint": item["hint"]} for item in payload
    ]
    return session, public


def grade_quiz(db: Session, quiz_id: int, answers: dict[int, str]) -> dict:
    session = db.get(QuizSession, quiz_id)
    if session is None:
        raise ValueError("آزمون پیدا نشد.")
    questions = json.loads(session.questions_json)
    results = []
    correct = 0
    for question in questions:
        qid = question["id"]
        user_answer = str(answers.get(qid, "")).strip()
        is_correct = bool(user_answer) and answers_match(user_answer, question["answer"])
        if is_correct:
            correct += 1
        results.append(
            {
                "id": qid,
                "prompt": question["prompt"],
                "user_answer": user_answer or "بدون پاسخ",
                "correct_answer": question["answer"],
                "is_correct": is_correct,
                "explanation": question["explanation"],
            }
        )
    total = len(questions)
    percent = round(100 * correct / total) if total else 0
    if percent == 100:
        feedback = "عالی بود! 🌟 همه‌ی سؤال‌ها درست بود. آفرین به این پشتکار."
    elif percent >= 70:
        feedback = "خیلی خوب پیش رفتی. چند مورد را با هم مرور می‌کنیم و قوی‌تر می‌شوی."
    elif percent >= 40:
        feedback = "شروع خوبی است. اشتباه‌ها طبیعی‌اند؛ توضیحات را بخوان و دوباره تمرین کن."
    else:
        feedback = "اشکالی ندارد. با هم قدم‌به‌قدم جلو می‌رویم. اول درس را مرور کن و بعد دوباره آزمون بده."
    return {
        "quiz_id": quiz_id,
        "score": correct,
        "total": total,
        "percent": percent,
        "feedback": feedback,
        "results": results,
        "topic_title": topic_title(session.topic),
    }
