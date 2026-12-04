import asyncio

import httpx

from app.services.ai_service import OpenAICompatibleProvider


def test_ollama_calculator_roundtrip(monkeypatch):
    requests = []

    def handle(request):
        import json
        payload = json.loads(request.content)
        requests.append(payload)
        assert request.url.path == "/api/chat"
        assert payload["think"] is False
        if len(requests) == 1:
            return httpx.Response(200, json={"message": {
                "role": "assistant", "content": "",
                "tool_calls": [{"function": {"name": "calculate", "arguments": {"expression": "1/2+1/3"}}}],
            }})
        assert payload["messages"][-1] == {"role": "tool", "tool_name": "calculate", "content": "5/6"}
        return httpx.Response(200, json={"message": {"role": "assistant", "content": "جواب $5/6$ است."}})

    original = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: original(transport=httpx.MockTransport(handle), **kwargs))
    provider = OpenAICompatibleProvider("ollama", "http://localhost:11434/v1", "", "qwen3:8b")
    reply = asyncio.run(provider.complete([{"role": "user", "content": "نصف به علاوه یک سوم؟"}]))
    assert "5/6" in reply
    assert len(requests) == 2


def test_ollama_reports_invalid_tool_input_to_model(monkeypatch):
    calls = 0

    def handle(request):
        import json
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(200, json={"message": {
                "role": "assistant", "content": "",
                "tool_calls": [{"function": {"name": "calculate", "arguments": {"expression": "8/0"}}}],
            }})
        payload = json.loads(request.content)
        assert "خطای محاسبه" in payload["messages"][-1]["content"]
        return httpx.Response(200, json={"message": {"role": "assistant", "content": "تقسیم بر صفر تعریف نشده است."}})

    original = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kwargs: original(transport=httpx.MockTransport(handle), **kwargs))
    provider = OpenAICompatibleProvider("ollama", "http://localhost:11434/v1", "", "qwen3:8b")
    assert "صفر" in asyncio.run(provider.complete([{"role": "user", "content": "۸ تقسیم بر صفر"}]))
