"""Every challenge must be solvable, and must reject unfinished work."""
import pytest
from solutions import SOLUTIONS

from app.agents import _tests_for
from app.content import TOPICS
from app.sandbox import run_tests


@pytest.mark.parametrize("topic", TOPICS)
def test_challenge(topic):
    project, answers = TOPICS[topic]["project"], SOLUTIONS[topic]
    for stage in ("build", "modify", "debug"):
        result = run_tests(answers[stage], _tests_for(project, stage))
        assert result["passed"], (stage, result)
    # Starters, unchanged code and the original bug must all fail.
    for code, stage in ((project["guided"], "build"), (project["open"], "build"),
                        (answers["build"], "modify"), (project["debug"]["code"], "debug")):
        assert not run_tests(code, _tests_for(project, stage))["passed"], (stage, code)


def test_quiz_answers_point_at_an_option():
    for topic in TOPICS.values():
        for item in topic["quiz"]:
            assert 0 <= item["answer"] < len(item["options"])
