"""Gemini requests, with the network replaced by fakes."""
import json

import httpx

from app import llm

GOOD = {"candidates": [{"content": {"parts": [{"text": json.dumps({"hint": "ok"})}]}}]}


def fake_gemini(monkeypatch, replies):
    """replies: one item per expected call, a status code or an exception."""
    called = []

    def post(url, **options):
        called.append(url.split("/models/")[1].split(":")[0])
        assert "secret" not in url and options["headers"]["x-goog-api-key"] == "secret"
        reply = replies[len(called) - 1]
        if isinstance(reply, Exception):
            raise reply
        return httpx.Response(reply, json=GOOD if reply == 200 else {}, request=httpx.Request("POST", url))

    monkeypatch.setenv("GEMINI_API_KEY", "secret")
    monkeypatch.setenv("GEMINI_MODEL", "main-model")
    monkeypatch.setattr(llm.httpx, "post", post)
    return called


def test_main_model_is_used_first(monkeypatch):
    called = fake_gemini(monkeypatch, [200])
    assert llm.ask_json("x", {}) == {"hint": "ok"} and called == ["main-model"]


def test_backup_model_answers_when_the_main_one_is_busy(monkeypatch):
    for problem in (503, 429, httpx.ReadTimeout("slow")):
        called = fake_gemini(monkeypatch, [problem, 200])
        assert llm.ask_json("x", {}) == {"hint": "ok"}
        assert called == ["main-model", llm.BACKUP_MODEL] and llm.last_error is None


def test_none_is_returned_when_both_fail(monkeypatch):
    fake_gemini(monkeypatch, [503, 503])
    assert llm.ask_json("x", {}) is None and "busy" in llm.last_error


def test_no_request_without_a_key(monkeypatch):
    called = fake_gemini(monkeypatch, [])
    monkeypatch.setenv("GEMINI_API_KEY", "")
    assert llm.ask_json("x", {}) is None and called == []
