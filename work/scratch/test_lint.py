"""pytest: lint + render + gender-lint self-tests (negative cases must be caught)."""
import pytest

from lint_hi_gender import violations
from lint_prompt import lint
from promptlib import VARS, classify_exit, load_anchors, load_prompt, spoken_lines
from render_prompt import RenderError, render

SRC = load_prompt()


def rules(src):
    return {i["rule"] for i in lint(src) if i["sev"] == "error"}


def test_prompt_clean():
    assert rules(SRC) == set()


def test_spoken_lines_detected():
    sl = spoken_lines(SRC)
    assert len(sl) >= 60
    assert {s.tag for s in sl} == {"EN", "HI", "HI-F", "HI-M"}
    assert sum(s.kind == "exit" for s in sl) == 24  # 12 exits x EN/HI


def test_every_exit_has_two_lines():
    anchors = load_anchors()
    exits = [classify_exit(s.text, anchors) for s in spoken_lines(SRC) if s.kind == "exit"]
    for x in anchors:
        assert sum(x in e for e in exits) == 2, x


@pytest.mark.parametrize("bad,rule", [
    ("Agent (EN): The rate is 9.5% per annum.", "L-NOINVENT"),
    ("Agent (EN): Your LAP is ready.", "L-TTS-05"),
    ("Agent (EN): You can get 75,00,000 now.", "L-TTS-04"),
    ("Agent (EN): Note: this is **important**.", "L-TTS-01"),
    ("Agent (HI-F): मैं बता सकता हूँ।", "L-HI-F"),
    ("Agent (HI-M): मैं कॉल कर रही हूँ।", "L-HI-M"),
    ("Agent (HI): मैं नोट कर लूँगी।", "L-HI-N"),
    ("Agent (EN): Hi from Home Credit.", "L-BRAND"),
    ("Agent (EN): We'll call you back then, sorry for the trouble.", "L-ANCHOR"),
    ("{stray}", "L-BRACE"),
    ("{{unknown_var}}", "L-BRACE"),
])
def test_negative(bad, rule):
    src = SRC.replace("## P17 · CALL CONTEXT", bad + "\n\n## P17 · CALL CONTEXT")
    assert rule in rules(src)


def test_missing_var_detected():
    src = SRC.replace("{{customer_utterance}}", "customer_utterance")
    assert "L-VAR-01" in rules(src)


def test_missing_gate_detected():
    src = SRC.replace("Income is received in cash", "Income is odd")
    assert "L-GATE" in rules(src)


def test_render_targets():
    b = render(SRC, "bolna")
    assert "{agent_name}" in b and "{{" not in b
    assert b.format_map({k: "" for k in VARS}) is not None
    r = render(SRC, "retell")
    assert "{{agent_gender}}" in r
    s = render(SRC, "sim", {"agent_name": "Meera"})
    assert "Meera" in s and "{" not in s
    with pytest.raises(RenderError):
        render("x {oops} y", "bolna")


@pytest.mark.parametrize("text,g,ok", [
    ("मैं बता सकती हूँ", "female", True),
    ("मैं बता सकता हूँ", "female", False),
    ("मैं समझ गई", "male", False),
    ("जी, समझ गया।", "male", True),
    ("मैं नोट कर लूँगा", "female", False),
    ("नोट कर लिया है, हम आपको कॉल करेंगे", "neutral", True),
    ("क्या मेरी बात राजेश जी से हो रही है?", "male", True),
    ("मैं AI असिस्टेंट ही हूँ", "neutral", True),
    ("मैं पूछ रहा था", "female", False),
    ("मैं पूछ रही थी", "neutral", False),
    ("यहाँ हूँ", "neutral", True),
])
def test_gender(text, g, ok):
    assert (violations(text, g) == []) is ok, violations(text, g)
