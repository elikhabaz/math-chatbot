import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.api import (
    QuizGenerateRequest,
    QuizGenerateResponse,
    QuizQuestionPublic,
    QuizQuestionResult,
    QuizSubmitRequest,
    QuizSubmitResponse,
)
from app.services import quiz_service
from app.services.math_service import topic_title

logger = logging.getLogger(__name__)
router = APIRouter(tags=["quiz"])


@router.post("/api/quiz/generate", response_model=QuizGenerateResponse)
def generate_quiz(payload: QuizGenerateRequest, db: Session = Depends(get_db)) -> QuizGenerateResponse:
    session, questions = quiz_service.create_quiz(db, payload.topic, payload.count)
    return QuizGenerateResponse(
        quiz_id=session.id,
        topic=session.topic,
        topic_title=topic_title(session.topic),
        questions=[QuizQuestionPublic(**item) for item in questions],
    )


@router.post("/api/quiz/submit", response_model=QuizSubmitResponse)
def submit_quiz(payload: QuizSubmitRequest, db: Session = Depends(get_db)) -> QuizSubmitResponse:
    try:
        graded = quiz_service.grade_quiz(db, payload.quiz_id, payload.answers)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception:
        logger.exception("Quiz grading failed")
        raise HTTPException(status_code=500, detail="نتیجه آزمون آماده نشد. دوباره تلاش کن.")
    return QuizSubmitResponse(
        quiz_id=graded["quiz_id"],
        score=graded["score"],
        total=graded["total"],
        percent=graded["percent"],
        feedback=graded["feedback"],
        results=[QuizQuestionResult(**item) for item in graded["results"]],
    )
