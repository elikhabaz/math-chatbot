from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

LearningMode = Literal["learn", "practice", "quiz"]


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    conversation_id: int | None = None
    mode: LearningMode = "learn"
    topic: str | None = Field(default=None, max_length=50)


class MessageOut(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatResponse(BaseModel):
    conversation_id: int
    reply: str
    mode: LearningMode
    topic: str | None = None
    provider: str


class ConversationSummary(BaseModel):
    id: int
    title: str
    mode: str
    topic: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}


class ChatHistoryResponse(BaseModel):
    conversations: list[ConversationSummary] = []
    messages: list[MessageOut] = []
    conversation_id: int | None = None


class Lesson(BaseModel):
    id: str
    title: str
    description: str
    icon: str


class LessonsResponse(BaseModel):
    lessons: list[Lesson]


class QuizGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=50)
    count: int = Field(default=5, ge=3, le=8)


class QuizQuestionPublic(BaseModel):
    id: int
    prompt: str
    hint: str


class QuizGenerateResponse(BaseModel):
    quiz_id: int
    topic: str
    topic_title: str
    questions: list[QuizQuestionPublic]


class QuizSubmitRequest(BaseModel):
    quiz_id: int
    answers: dict[int, str]

    @field_validator("answers", mode="before")
    @classmethod
    def coerce_answer_keys(cls, value: object) -> object:
        if isinstance(value, dict):
            return {int(key): str(val) for key, val in value.items()}
        return value


class QuizQuestionResult(BaseModel):
    id: int
    prompt: str
    user_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str


class QuizSubmitResponse(BaseModel):
    quiz_id: int
    score: int
    total: int
    percent: int
    feedback: str
    results: list[QuizQuestionResult]


class HealthResponse(BaseModel):
    status: str
    app: str
    ai_provider: str


class ErrorResponse(BaseModel):
    detail: str
