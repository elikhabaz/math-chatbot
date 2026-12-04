from __future__ import annotations

import json
import logging
import re
from typing import Protocol

import httpx

from app.config import settings
from app.core.prompts import SYSTEM_PROMPT, WELCOME_MESSAGE
from app.services.calculator import CALCULATOR_TOOL, calculate
from app.services.math_service import (
    Exercise,
    answers_match,
    detect_topic,
    extract_answer_candidate,
    generate_exercise,
    is_known_topic,
    lesson_for,
    looks_like_answer,
    topic_title,
)

logger = logging.getLogger(__name__)

MODE_LABELS = {"learn": "آموزش", "practice": "تمرین", "quiz": "آزمون"}


class AIProvider(Protocol):
    name: str

    async def complete(self, messages: list[dict[str, str]]) -> str: ...


class RuleBasedProvider:
    name = "rule"

    async def complete(self, messages: list[dict[str, str]]) -> str:
        raise NotImplementedError("Rule-based provider uses generate_rule_reply.")


class OpenAICompatibleProvider:
    def __init__(self, name: str, base_url: str, api_key: str, model: str) -> None:
        self.name = name
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model

    async def complete(self, messages: list[dict[str, str]]) -> str:
        if self.name == "ollama":
            return await self._ollama_complete(messages)
        url = f"{self.base_url}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {
            "model": self.model,
            "temperature": 0.4,
            "messages": messages,
        }
        async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT_SECONDS) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    async def _ollama_complete(self, messages: list[dict[str, str]]) -> str:
        # Native endpoint keeps reasoning separate and supports calculator calls.
        base = self.base_url.removesuffix("/v1")
        conversation = list(messages)
        async with httpx.AsyncClient(timeout=settings.AI_TIMEOUT_SECONDS) as client:
            for attempt in range(4):
                payload = {
                    "model": self.model, "messages": conversation,
                    "stream": False, "think": False, "keep_alive": "30m",
                    "options": {"temperature": 0.3, "num_ctx": 4096, "num_predict": 900},
                }
                if attempt < 3:
                    payload["tools"] = [CALCULATOR_TOOL]
                response = await client.post(f"{base}/api/chat", json=payload)
                response.raise_for_status()
                message = response.json()["message"]
                calls = message.get("tool_calls") or []
                if not calls:
                    reply = re.sub(r"<think>.*?</think>", "", message.get("content", ""), flags=re.S).strip()
                    if not reply:
                        raise ValueError("Model returned an empty answer")
                    return reply
                conversation.append(message)
                for call in calls[:4]:
                    function = call.get("function", {})
                    try:
                        if function.get("name") != "calculate":
                            raise ValueError("ابزار ناشناخته است.")
                        arguments = function.get("arguments", {})
                        if isinstance(arguments, str):
                            arguments = json.loads(arguments)
                        result = calculate(arguments["expression"])
                    except (ValueError, KeyError, TypeError) as error:
                        result = f"خطای محاسبه: {error}"
                    conversation.append({"role": "tool", "tool_name": function.get("name", "calculate"), "content": result})
        raise ValueError("Model exceeded calculator call limit")


def _openai_provider() -> OpenAICompatibleProvider:
    return OpenAICompatibleProvider(
        "openai",
        settings.OPENAI_BASE_URL,
        settings.OPENAI_API_KEY,
        settings.OPENAI_MODEL,
    )


def _ollama_provider() -> OpenAICompatibleProvider:
    return OpenAICompatibleProvider(
        "ollama",
        settings.OLLAMA_BASE_URL,
        settings.OLLAMA_API_KEY,
        settings.OLLAMA_MODEL,
    )


def resolve_provider() -> tuple[str, AIProvider | None]:
    choice = (settings.AI_PROVIDER or "auto").strip().lower()
    if choice in {"rule", "demo", "none"}:
        return "rule", None
    if choice == "openai":
        if settings.OPENAI_API_KEY:
            return "openai", _openai_provider()
        logger.warning("OPENAI_API_KEY is empty; using rule-based mode.")
        return "rule", None
    if choice == "ollama":
        return "ollama", _ollama_provider()
    if settings.OPENAI_API_KEY:
        return "openai", _openai_provider()
    return "rule", None


def build_llm_messages(
    history: list[dict[str, str]],
    user_message: str,
    mode: str,
    topic: str | None,
) -> list[dict[str, str]]:
    topic_line = topic_title(topic) if topic else "هنوز موضوع خاصی انتخاب نشده"
    extra = (
        f"حالت فعلی: {MODE_LABELS.get(mode, mode)}.\n"
        f"موضوع فعلی: {topic_line} ({topic or '-'}).\n"
        "اگر دانش‌آموز موضوع خواست، همان را ادامه بده."
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\n" + extra},
    ]
    for item in history[-12:]:
        messages.append({"role": item["role"], "content": item["content"]})
    messages.append({"role": "user", "content": user_message})
    return messages


def generate_rule_reply(
    user_message: str,
    mode: str,
    topic: str | None,
    context: dict,
) -> tuple[str, dict, str | None]:
    pending = context.get("pending")
    topic = detect_topic(user_message, topic)
    lowered = user_message.strip()
    greetings = {"سلام", "سلام!", "سلام.", "درود", "درود!", "hi", "hello", "چطوری"}
    if lowered.lower() in greetings and not pending and not is_known_topic(topic):
        reply = WELCOME_MESSAGE + "\n\nاز منوی کناری یک موضوع یا حالت یادگیری انتخاب کن."
        return reply, context, topic

    if pending and looks_like_answer(user_message):
        candidate = extract_answer_candidate(user_message)
        expected = pending.get("answer", "")
        attempts = int(pending.get("attempts", 0)) + 1
        if answers_match(candidate, expected):
            context["pending"] = None
            encouragement = "آفرین! 🌟 جوابت درست بود.\n\n" + pending.get("explanation", "")
            follow = _next_prompt(mode, topic, context)
            return encouragement + "\n\n" + follow, context, topic

        if attempts == 1:
            pending["attempts"] = attempts
            context["pending"] = pending
            hint = pending.get("hint") or "یک بار دیگر با آرامش فکر کن."
            return (
                f"نزدیک شدی، ولی هنوز دقیق نیست. اشکالی ندارد.\nراهنمایی: {hint}\n"
                "دوباره امتحان کن.",
                context,
                topic,
            )
        context["pending"] = None
        explanation = pending.get("explanation", "")
        follow = _next_prompt(mode, topic, context)
        return (
            f"جواب درست {expected} بود.\n{explanation}\n\nحالا با هم ادامه می‌دهیم.\n\n{follow}",
            context,
            topic,
        )

    if mode == "practice":
        return _give_exercise(topic, context, intro=True), context, topic
    if mode == "quiz":
        return (
            "برای آزمون، از دکمه «شروع آزمون» بالای صفحه استفاده کن "
            "یا از منو حالت آزمون را بزن. اگر سؤال خاصی داری همین‌جا بپرس.",
            context,
            topic,
        )

    if topic and is_known_topic(topic):
        exercise = generate_exercise(topic)
        context["pending"] = _pending_from(exercise)
        text = (
            f"موضوع: **{topic_title(topic)}**\n\n"
            f"{lesson_for(topic)}\n\n"
            f"حالا یک تمرین کوچک:\n{exercise.prompt}"
        )
        return text, context, topic

    return (
        "خوشحالم که اینجایی. می‌توانیم از این موضوع‌ها شروع کنیم:\n"
        "- جمع و تفریق\n- ضرب و تقسیم\n- کسرها\n- اعداد اعشاری\n- درصد\n- جبر مقدماتی\n- هندسه پایه\n\n"
        "کدام را دوست داری؟",
        context,
        topic,
    )


def _pending_from(exercise: Exercise) -> dict:
    return {
        "prompt": exercise.prompt,
        "answer": exercise.answer,
        "hint": exercise.hint,
        "explanation": exercise.explanation,
        "attempts": 0,
    }


def _give_exercise(topic: str | None, context: dict, intro: bool) -> str:
    exercise = generate_exercise(topic)
    context["pending"] = _pending_from(exercise)
    prefix = "یک تمرین تازه برات آماده کردم.\n" if intro else "تمرین بعدی:\n"
    return prefix + exercise.prompt + "\n\nجواب را همین‌جا بنویس. اگر خواستی راهنمایی هم می‌دهم."


def _next_prompt(mode: str, topic: str | None, context: dict) -> str:
    if mode == "practice":
        return _give_exercise(topic, context, intro=False)
    if topic and is_known_topic(topic):
        exercise = generate_exercise(topic)
        context["pending"] = _pending_from(exercise)
        return "اگر آماده‌ای، این یکی را حل کن:\n" + exercise.prompt
    return "می‌خواهی موضوع دیگری را شروع کنیم یا همین را بیشتر تمرین کنیم؟"


async def generate_reply(
    user_message: str,
    mode: str,
    topic: str | None,
    history: list[dict[str, str]],
    context: dict,
) -> tuple[str, dict, str | None, str]:
    provider_name, provider = resolve_provider()
    if provider is None:
        reply, context, topic = generate_rule_reply(user_message, mode, topic, context)
        return reply, context, topic, provider_name

    messages = build_llm_messages(history, user_message, mode, topic)
    try:
        reply = await provider.complete(messages)
        topic = detect_topic(user_message, topic)
        return reply, context, topic, provider_name
    except Exception:
        logger.exception("AI provider %s failed; falling back to rule-based mode.", provider_name)
        reply, context, topic = generate_rule_reply(user_message, mode, topic, context)
        notice = (
            "الان اتصال به مدل هوش مصنوعی برقرار نشد؛ "
            "پس با حالت آموزشی داخلی ادامه می‌دهیم.\n\n"
        )
        return notice + reply, context, topic, "rule"


def dump_context(context: dict) -> str:
    return json.dumps(context, ensure_ascii=False)


def load_context(raw: str | None) -> dict:
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}
