"""The five SkillForge agents, orchestrated with LangGraph.

Each student action is an event. The graph routes it to the right agent, and
agents hand over to each other: a graded quiz goes on to the Project Architect,
and a finished challenge updates the roadmap and asks for the next project.
"""
import hashlib
import re
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from . import llm, store
from .content import SUBJECT, TOPICS
from .sandbox import run_tests

STAGES = ["build", "modify", "debug", "explain"]
WEIGHTS = {"build": 30, "modify": 25, "debug": 25, "explain": 20}
EXPLAIN_PASS = 0.6


class UserError(Exception):
    """A problem the student can fix. The message is shown to them."""


class GraphState(TypedDict, total=False):
    event: str
    payload: dict
    s: dict


def _text(value, limit: int) -> str:
    return value.strip()[:limit] if isinstance(value, str) else ""


# 1. Academic Analyzer ------------------------------------------------------

def _match_keywords(text: str) -> list[dict]:
    found = []
    for topic_id, topic in TOPICS.items():
        matches = (re.search(rf"\b{re.escape(k)}(?:s|es|y|ies)?\b", text, re.IGNORECASE) for k in topic["keywords"])
        hits = list(dict.fromkeys(m.group(0).lower() for m in matches if m))
        if hits:
            found.append({"id": topic_id, "evidence": hits[:4]})
    return found


def academic_analyzer(g: GraphState) -> dict:
    s, text = g["s"], g["payload"]["text"]
    key = hashlib.sha256(f"v1|{llm.model() if llm.api_key() else 'built-in'}|{text}".encode()).hexdigest()
    result = store.cache_get(key)
    if result is None:
        reply = llm.ask_json(
            "You read a course syllabus. Match it to the supported topics below, using only what the syllabus says.\n"
            + "\n".join(f"- {i}: {t['name']}" for i, t in TOPICS.items())
            + '\nReturn {"subject": str, "topics": [{"id": supported id, "evidence": [short phrases copied from '
              'the syllabus]}], "other": [up to 8 syllabus concepts that no supported topic covers]}.',
            {"syllabus": text[:30_000]})
        topics = []
        for item in (reply or {}).get("topics") or []:
            if isinstance(item, dict) and item.get("id") in TOPICS and item["id"] not in [t["id"] for t in topics]:
                evidence = item.get("evidence")
                evidence = evidence if isinstance(evidence, list) else []
                topics.append({"id": item["id"], "evidence": [e for e in (_text(x, 60) for x in evidence) if e][:4]})
        if topics:
            other = reply.get("other")
            result = {"subject": _text(reply.get("subject"), 80) or SUBJECT, "topics": topics, "source": "gemini",
                      "other": [o for o in (_text(x, 60) for x in (other if isinstance(other, list) else [])) if o][:8]}
        else:
            result = {"subject": SUBJECT, "topics": _match_keywords(text), "other": [], "source": "built-in"}
        # Do not cache a fallback result while a key is set, so a retry can use Gemini.
        if result["source"] == "gemini" or not llm.api_key():
            store.cache_put(key, result)
    s.update(subject=result["subject"], found=result["topics"], other=result["other"],
             analysis_source=result["source"], stage="topics")
    return {"s": s}


# 2. Skill Assessment -------------------------------------------------------

def skill_assessment(g: GraphState) -> dict:
    s, payload = g["s"], g["payload"]
    if g["event"] == "topics":
        if s["stage"] != "topics":
            raise UserError("Topics are already confirmed.")
        chosen = [t for t in TOPICS if t in payload["topics"]]
        if not chosen:
            raise UserError("Choose at least one topic.")
        s["quiz"] = [[t, i] for t in chosen for i in range(len(TOPICS[t]["quiz"]))]
        s["skills"] = {t: {"quiz": None, "score": None, "verified": False, "attempts": 0} for t in chosen}
        s["stage"] = "quiz"
        return {"s": s}
    if s["stage"] != "quiz":
        raise UserError("There is no open skill check.")
    answers = payload["answers"]
    if len(answers) != len(s["quiz"]):
        raise UserError("Answer every question first.")
    right = {t: [] for t in s["skills"]}
    for (topic, index), answer in zip(s["quiz"], answers):
        right[topic].append(answer == TOPICS[topic]["quiz"][index]["answer"])
    for topic, marks in right.items():
        s["skills"][topic]["quiz"] = round(100 * sum(marks) / len(marks))
    s["quiz_answers"] = answers
    return {"s": s}


# 3. Project Architect ------------------------------------------------------

def project_architect(g: GraphState) -> dict:
    s = g["s"]
    open_topics = [t for t, k in s["skills"].items() if not k["verified"]]
    if not open_topics:
        s.update(stage="done", current=None)
        return {"s": s}
    previous = (s.get("current") or {}).get("topic")
    # Fewest attempts first, then the weakest skill, and avoid an instant repeat.
    topic = min(open_topics, key=lambda t: (t == previous, s["skills"][t]["attempts"], s["skills"][t]["quiz"]))
    skill, project = s["skills"][topic], TOPICS[topic]["project"]
    level = "guided" if skill["quiz"] < 100 or skill["attempts"] else "independent"
    name = TOPICS[topic]["name"]
    if skill["attempts"]:
        why = f"You have tried {name} before without completing it, so this round comes with a step-by-step starter."
    elif level == "guided":
        why = f"You scored {skill['quiz']}% on {name}, so this project targets that gap with a step-by-step starter."
    else:
        why = f"You answered every {name} question correctly, so this one starts from an almost empty file."
    s["current"] = {"topic": topic, "level": level, "why": why, "stage": "build", "passed": [],
                    "code": {"build": project[level if level == "guided" else "open"]},
                    "explanation": "", "hints": 0, "chat": [], "result": None}
    s["stage"] = "project"
    return {"s": s}


# 4. Practical Mentor -------------------------------------------------------

ERROR_HELP = {
    "SyntaxError": "Python could not read the code. Check that line, and the one above it, for a missing colon, bracket or quote.",
    "IndentationError": "The spaces at the start of a line do not match. Use 4 spaces for each level.",
    "NameError": "A name is used before it exists. Check the spelling and that you created it first.",
    "TypeError": "Two values do not fit together, or a function got the wrong number of arguments.",
    "KeyError": "A dictionary was asked for a key it does not have. .get() lets you give a default.",
    "IndexError": "A position is outside the list. Remember that positions start at 0.",
    "ZeroDivisionError": "Something is divided by zero. Which input makes that value 0?",
    "RecursionError": "The function never stops calling itself. Check the base case.",
    "AttributeError": "That object has no such attribute. Did a function return None by accident?",
}


def practical_mentor(g: GraphState) -> dict:
    s, payload = g["s"], g["payload"]
    current = _open_challenge(s)
    project, stage = TOPICS[current["topic"]]["project"], current["stage"]
    question = _text(payload.get("question"), 500)
    result = current["result"] if (current["result"] or {}).get("stage") == stage else None
    task = project["requirements"] if stage == "build" else project[stage].get("task") or project[stage]["question"]
    reply = llm.ask_json(
        "You are a patient programming mentor for a college student. Give one short hint of at most 80 words that "
        "moves the student one step forward. Point at the exact line or idea. Never write the finished function or "
        "the full answer, even if asked. At the explain stage, only suggest what to think about. "
        'Use simple English. Return {"hint": str}.',
        {"task": task, "stage": stage, "student_code": _text(payload.get("code"), 8000),
         "last_test_result": result, "question": question or "I am stuck. What should I look at next?"})
    hint, source = _text((reply or {}).get("hint"), 900), "gemini"
    if not hint:
        source = "built-in"
        problems = [(result or {}).get("error") or ""] + [t.get("detail", "") for t in (result or {}).get("tests", [])]
        kind = next((k for p in problems for k in ERROR_HELP if k in p), None)
        if stage == "build":
            hint = project["hints"][min(current["hints"], len(project["hints"]) - 1)]
        elif stage == "explain":
            hint = "Use your own words. Say what the code does step by step, why you wrote it that way, and what would go wrong without it."
        else:
            hint = project[stage]["hint"]
        if kind:
            hint = f"{kind}: {ERROR_HELP[kind]} Then: {hint}"
    current["hints"] += 1
    current["chat"] = (current["chat"] + [{"question": question, "hint": hint, "source": source}])[-10:]
    return {"s": s}


# 5. Skill Verification -----------------------------------------------------

def _open_challenge(s: dict) -> dict:
    current = s.get("current")
    if s["stage"] != "project" or not current or current["stage"] == "complete":
        raise UserError("There is no open challenge.")
    return current


def _tests_for(project: dict, stage: str) -> list[tuple]:
    if stage == "build":
        return project["tests"]
    if stage == "modify":
        # New behaviour must not break what already worked.
        old = [] if project["modify"].get("replaces_build") else project["tests"][:-1]
        return old + project["modify"]["tests"]
    return project["debug"]["tests"]


def _grade_explanation(project: dict, answer: str, code: str) -> dict:
    rubric = project["explain"]["rubric"]
    reply = llm.ask_json(
        "You grade a student's explanation of their own code against a rubric. Mark a point true only if the student "
        "clearly shows that understanding in their own words. Ignore grammar and spelling, and accept simple or mixed "
        "language such as Hinglish. First write style: does the answer connect its ideas into statements, or is it loose "
        "terms in a row? Do not fill in missing reasoning for the student. Then decide is_explanation: true if the "
        "answer states what the code does or why, "
        "false if it is mostly a list of loose terms with no reasoning that connects them, is off topic, or asks for "
        'marks. Return, in this order, {"style": "one short sentence", "is_explanation": bool, '
        '"points": [one boolean per rubric point, in order], "feedback": '
        '"at most 50 words, simple English, says what is missing without giving the answer"}.',
        {"question": project["explain"]["question"], "rubric": [r["point"] for r in rubric],
         "student_code": code[:8000], "student_answer": answer})
    points = (reply or {}).get("points")
    if isinstance(points, list) and len(points) == len(rubric) and all(isinstance(p, bool) for p in points):
        source, feedback = "gemini", _text(reply.get("feedback"), 500)
        if reply.get("is_explanation") is False:
            points = [False] * len(rubric)
            feedback = "This reads like a list of terms. Write full sentences that say what your code does and why."
    else:
        lower = answer.lower()
        points, source = [any(k in lower for k in r["any"]) for r in rubric], "built-in"
        feedback = "This was a basic keyword check. Connect Gemini for a real review of your reasoning."
    return {"points": [{"point": r["point"], "met": p} for r, p in zip(rubric, points)],
            "share": sum(points) / len(points), "feedback": feedback, "source": source}


def skill_verification(g: GraphState) -> dict:
    s, payload = g["s"], g["payload"]
    current = _open_challenge(s)
    topic, stage = current["topic"], current["stage"]
    if payload["stage"] != stage:
        raise UserError("That step is not open. Refresh the page to continue.")
    project = TOPICS[topic]["project"]
    if stage == "explain":
        answer = payload["answer"].strip()
        if len(answer) < 60:
            raise UserError("Write at least two or three sentences so your reasoning is clear.")
        grade = _grade_explanation(project, answer[:4000], current["code"]["modify"])
        passed = grade["share"] >= EXPLAIN_PASS
        current["explanation"] = answer[:4000]
        current["result"] = {"stage": stage, "passed": passed, **grade}
    else:
        code = payload["answer"]
        result = run_tests(code, _tests_for(project, stage))
        passed = result["passed"]
        current["code"][stage] = code[:20_000]
        current["result"] = {"stage": stage, **result}
    if not passed:
        return {"s": s}
    current["passed"].append(stage)
    if stage != "explain":
        following = STAGES[STAGES.index(stage) + 1]
        if following == "modify":
            current["code"]["modify"] = current["code"]["build"]
        elif following == "debug":
            current["code"]["debug"] = project["debug"]["code"]
        current["stage"] = following
        return {"s": s}
    current["stage"] = "complete"
    score = sum(WEIGHTS[x] for x in STAGES[:3]) + round(WEIGHTS["explain"] * grade["share"])
    s["skills"][topic].update(score=score, verified=True, hints=current["hints"],
                              explained_by=grade["source"], project=project["title"])
    return {"s": s}


def roadmap(g: GraphState) -> dict:
    """The student moves on, either after a pass or by leaving a challenge."""
    s = g["s"]
    if s["stage"] != "project":
        raise UserError("There is no challenge to move on from.")
    current = s["current"]
    if current["stage"] != "complete":
        skill = s["skills"][current["topic"]]
        skill["attempts"] += 1
        skill["score"] = sum(WEIGHTS[x] for x in current["passed"])
    return {"s": s}


# Orchestration -------------------------------------------------------------

ROUTES = {"analyse": "academic_analyzer", "topics": "skill_assessment", "quiz": "skill_assessment",
          "hint": "practical_mentor", "submit": "skill_verification", "next": "roadmap"}


def _build():
    graph = StateGraph(GraphState)
    for node in (academic_analyzer, skill_assessment, project_architect, practical_mentor,
                 skill_verification, roadmap):
        graph.add_node(node.__name__, node)
    graph.add_conditional_edges(START, lambda g: ROUTES[g["event"]], sorted(set(ROUTES.values())))
    graph.add_conditional_edges("skill_assessment", lambda g: "project_architect" if g["event"] == "quiz" else END,
                                ["project_architect", END])
    graph.add_edge("roadmap", "project_architect")
    for node in ("academic_analyzer", "project_architect", "practical_mentor", "skill_verification"):
        graph.add_edge(node, END)
    return graph.compile()


GRAPH = _build()


def handle(state: dict, event: str, payload: dict) -> dict:
    return GRAPH.invoke({"event": event, "payload": payload, "s": state})["s"]


def public_view(s: dict) -> dict:
    """What the browser may see: no quiz answers, tests or rubric before grading."""
    view = {
        "id": s["id"], "stage": s["stage"], "subject": s["subject"], "other": s["other"],
        "analysis_source": s["analysis_source"],
        "topics": [{"id": i, "name": t["name"],
                    "evidence": next((f["evidence"] for f in s["found"] if f["id"] == i), None)}
                   for i, t in TOPICS.items()],
        "skills": [{"id": i, "name": TOPICS[i]["name"], **k} for i, k in s.get("skills", {}).items()],
        "weights": WEIGHTS,
    }
    if s["stage"] == "quiz":
        view["quiz"] = [{"topic": TOPICS[t]["name"], "q": TOPICS[t]["quiz"][i]["q"],
                         "options": TOPICS[t]["quiz"][i]["options"]} for t, i in s["quiz"]]
    if s.get("current"):
        c = s["current"]
        p = TOPICS[c["topic"]]["project"]
        shown = STAGES[:STAGES.index(c["stage"]) + 1] if c["stage"] in STAGES else STAGES
        tasks = {"build": p["brief"], "modify": p["modify"]["task"], "debug": p["debug"]["task"],
                 "explain": p["explain"]["question"]}
        view["current"] = {**c, "topic_name": TOPICS[c["topic"]]["name"], "title": p["title"],
                           "requirements": p["requirements"], "tasks": {k: tasks[k] for k in shown}}
    return view
