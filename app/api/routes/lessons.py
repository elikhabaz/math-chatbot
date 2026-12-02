from fastapi import APIRouter

from app.schemas.api import Lesson, LessonsResponse
from app.services.math_service import list_lessons

router = APIRouter(tags=["lessons"])


@router.get("/api/lessons", response_model=LessonsResponse)
def lessons() -> LessonsResponse:
    return LessonsResponse(lessons=[Lesson(**item) for item in list_lessons()])
