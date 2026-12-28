"""The full student journey through the HTTP API."""
import pymupdf
import pytest
from fastapi.testclient import TestClient
from solutions import SOLUTIONS

from app import agents, llm
from app.content import TOPICS
from app.main import app

client = TestClient(app, base_url="http://localhost")
SYLLABUS = "Unit 1: Loops and conditional statements. Unit 2: Strings. Unit 3: Exception handling."


def post(path, body=None, status=200):
    reply = client.post(path, json=body)
    assert reply.status_code == status, reply.text
    return reply.json()


def start(topics, right=True):
    view = client.post("/api/sessions", data={"text": SYLLABUS}).json()
    base = f"/api/sessions/{view['id']}"
    view = post(f"{base}/topics", {"topics": topics})
    keys = [q["answer"] for t in TOPICS if t in topics for q in TOPICS[t]["quiz"]]
    answers = keys if right else [(k + 1) % 4 for k in keys]
    return base, post(f"{base}/quiz", {"answers": answers})


def solve(base, topic):
    for stage in ("build", "modify", "debug", "explain"):
        view = post(f"{base}/submit", {"stage": stage, "answer": SOLUTIONS[topic][stage]})
        assert view["current"]["result"]["passed"], view["current"]["result"]
    return view


def test_syllabus_topics_are_found():
    view = client.post("/api/sessions", data={"text": SYLLABUS + " Course objectives apply."}).json()
    assert {t["id"] for t in view["topics"] if t["evidence"]} == {"control", "strings", "errors"}


def test_pdf_upload_and_bad_files():
    pdf = pymupdf.open()
    pdf.new_page().insert_text((72, 72), "Unit 1: Functions and recursion in Python")
    reply = client.post("/api/sessions", files={"file": ("s.pdf", pdf.tobytes())})
    assert [t["id"] for t in reply.json()["topics"] if t["evidence"]] == ["functions"]
    assert client.post("/api/sessions", files={"file": ("s.pdf", b"%PDF-broken")}).status_code == 400
    assert client.post("/api/sessions", files={"file": ("s.exe", b"MZ" * 40)}).status_code == 400
    assert client.post("/api/sessions", files={"file": ("s.txt", b"a" * (5 * 1024 * 1024 + 1))}).status_code == 413


@pytest.mark.parametrize("topic", TOPICS)
def test_each_topic_can_be_verified(topic):
    base, view = start([topic])
    assert view["current"]["level"] == "independent"
    view = solve(base, topic)
    assert view["skills"][0]["verified"] and view["skills"][0]["score"] == 100
    assert post(f"{base}/next")["stage"] == "done"
    assert client.get(base).json()["stage"] == "done"


def test_weak_skill_comes_first_with_more_support():
    view = client.post("/api/sessions", data={"text": SYLLABUS}).json()
    base = f"/api/sessions/{view['id']}"
    post(f"{base}/topics", {"topics": ["control", "strings"]})
    good = [q["answer"] for q in TOPICS["control"]["quiz"]]
    view = post(f"{base}/quiz", {"answers": good + [3, 3]})
    assert view["current"]["topic"] == "strings" and view["current"]["level"] == "guided"


def test_leaving_a_challenge_does_not_verify_it():
    base, view = start(["control", "strings"], right=False)
    first = view["current"]["topic"]
    post(f"{base}/submit", {"stage": "build", "answer": SOLUTIONS[first]["build"]})
    view = post(f"{base}/next")
    left = next(s for s in view["skills"] if s["id"] == first)
    assert view["current"]["topic"] != first
    assert not left["verified"] and left["score"] == 30


def test_steps_cannot_be_skipped():
    base, _ = start(["control"])
    post(f"{base}/submit", {"stage": "explain", "answer": "x" * 80}, status=409)
    post(f"{base}/quiz", {"answers": [0, 0]}, status=409)


def test_secrets_stay_on_the_server():
    view = client.post("/api/sessions", data={"text": SYLLABUS}).json()
    view = post(f"/api/sessions/{view['id']}/topics", {"topics": ["control"]})
    assert all(set(q) == {"topic", "q", "options"} for q in view["quiz"])
    _, view = start(["control"])
    assert "rubric" not in str(view) and "L" not in view["current"]["tasks"].get("modify", "")


def test_weak_explanation_can_be_retried():
    base, _ = start(["control"])
    for stage in ("build", "modify", "debug"):
        post(f"{base}/submit", {"stage": stage, "answer": SOLUTIONS["control"][stage]})
    post(f"{base}/submit", {"stage": "explain", "answer": "It works."}, status=409)
    view = post(f"{base}/submit", {"stage": "explain", "answer": "I wrote this program because it was asked and I think it is very good work."})
    assert not view["current"]["result"]["passed"] and view["current"]["stage"] == "explain"
    view = post(f"{base}/submit", {"stage": "explain", "answer": SOLUTIONS["control"]["explain"]})
    assert view["skills"][0]["verified"]


def test_mentor_explains_the_last_error():
    base, _ = start(["control"])
    post(f"{base}/submit", {"stage": "build", "answer": "def attendance(days)\n    pass"})
    view = post(f"{base}/hint", {"question": "help"})
    assert "SyntaxError" in view["current"]["chat"][0]["hint"]


def test_gemini_replies_are_used_and_bad_ones_ignored(monkeypatch):
    replies = {"value": {"points": [True, False, False], "feedback": "Say more."}}
    monkeypatch.setattr(llm, "ask_json", lambda *a: replies["value"])
    project = TOPICS["control"]["project"]
    grade = agents._grade_explanation(project, "count divided by zero", "")
    assert grade["source"] == "gemini" and grade["share"] < 0.5
    replies["value"] = {"is_explanation": False, "points": [True, True, True], "feedback": ""}
    assert agents._grade_explanation(project, "count divided zero", "")["share"] == 0
    for bad in ({"points": [True]}, {"points": "yes"}, {}, None):
        replies["value"] = bad
        assert agents._grade_explanation(project, "count divided by zero", "")["source"] == "built-in"


def test_other_hosts_are_refused():
    assert client.get("/api/health", headers={"host": "evil.example"}).status_code == 400
