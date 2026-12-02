from fastapi import APIRouter

from app.api.routes import chat, health, lessons, quiz

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(lessons.router)
api_router.include_router(quiz.router)
