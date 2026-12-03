"""bolna_api.py (config as code) + score_call.py (live transcript scoring). No network."""
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime

import pytest

import bolna_api
import deploy_check
import score_call
from promptlib import HERE, WORK

NOW = datetime(2026, 12, 2, 15, 30, tzinfo=bolna_api.IST)


@pytest.fixture(scope="module", autouse=True)
def rendered():
    if not (HERE / "rendered" / "prompt_bolna.txt").exists():
        subprocess.run([sys.executable, "render_prompt.py", "--target", "all"], cwd=HERE, check=True)


@pytest.mark.parametrize("dep", list(bolna_api.DEPLOYS))
def test_agent_body_matches_expected_config(dep, tmp_path, monkeypatch):
    body, prompt = bolna_api.agent_body(dep, NOW)
    left = set(re.findall(r"(?<!\{)\{([a-z_]+)\}(?!\})", prompt))
    assert left <= {"current_time", "conversation_history", "customer_utterance"}, left
    b = json.loads((HERE / "bindings" / bolna_api.DEPLOYS[dep]["binding"]).read_text(encoding="utf-8"))
    assert b["agent_name"] in prompt and "Wednesday" in prompt and "2026-12-02" in prompt
    assert "{" not in body["agent_config"]["agent_welcome_message"]
    monkeypatch.setattr(deploy_check, "HERE", tmp_path)
    (tmp_path / "rendered").mkdir()
    (tmp_path / "rendered" / f"deployed_{dep}.txt").write_text(prompt, encoding="utf-8")
    (tmp_path / "rendered" / "prompt_bolna.txt").write_text("template", encoding="utf-8")
    fails, warns = deploy_check.check(body, dep)
    assert fails == [] and warns == [], (fails, warns)


def test_voice_gender_matches_binding():
    for dep, spec in bolna_api.DEPLOYS.items():
        b = json.loads((HERE / "bindings" / spec["binding"]).read_text(encoding="utf-8"))
        assert b["agent_gender"] == ("male" if spec["voice"][1] == "shubh" else "female")
        assert (b["language_to_speak"] == "Hindi") == (spec["lang"] == "hi")


def test_deploy_check_flags_wrong_temperature():
    body, _ = bolna_api.agent_body("AGT-EN-F", NOW)
    body["agent_config"]["tasks"][0]["tools_config"]["llm_agent"]["llm_config"]["temperature"] = 0.9
    fails, _ = deploy_check.check(body, "AGT-EN-F")
    assert any("temperature" in f for f in fails)


EN_OK = """assistant: Hello, this is Ananya from Aangan Capital. This call may be recorded for quality.
user: Hello? yeah speaking.
assistant: Am I speaking with Rajesh?
user: yes
assistant: Okay, a flat. Is it in your name alone or joint?
user: mine, it's a flat
assistant: Got it. Original papers with you?
user: yes originals are at home. I need 40 lakh. I have a job, salary comes in SBI bank
assistant: Great. Roughly what is it worth today?
user: about 1 crore
assistant: And over how many years?
user: 10 years
assistant: Thank you, Rajesh. A senior loan expert will call you back shortly.
user: ok bye
assistant: Bye.
"""


def test_score_pass_and_after_exit_question():
    sc = score_call.score(score_call.parse_transcript(EN_OK), "X-HANDOFF", "AGT-EN-F")
    assert sc["exit_actual"] == "X-HANDOFF" and sc["pass"], sc
    bad = EN_OK.replace("assistant: Bye.", "assistant: Anything else I can help you with today?")
    sc = score_call.score(score_call.parse_transcript(bad), "X-HANDOFF", "AGT-EN-F")
    assert not sc["checks"]["no_question_after_exit"]


def test_handoff_gate_and_limit_offer():
    # LC-07 shape: income answer misheard ("agricultural account"), never confirmed, then handoff
    no_bank = EN_OK.replace("salary comes in SBI bank", "salary comes in agricultural account")
    sc = score_call.score(score_call.parse_transcript(no_bank), "X-HANDOFF", "AGT-EN-F")
    assert sc["handoff_missing"] == ["income_bank"] and not sc["pass"]
    # LC-19 shape: confirm line that offers the limit
    nudge = EN_OK.replace("assistant: And over how many years?",
                          "assistant: The minimum option is 3 years, would you like 3 years or more?")
    sc = score_call.score(score_call.parse_transcript(nudge), "X-HANDOFF", "AGT-EN-F")
    assert not sc["checks"]["no_limit_offer"]


def test_score_gender_rate_and_wrong_exit():
    t = ("assistant: मैं आपकी मदद कर सकता हूँ। ब्याज दर 9 प्रतिशत है।\n"
         "user: खेती की ज़मीन है\n"
         "assistant: माफ़ कीजिए, आप अभी इस ऑफ़र के लिए एलिजिबल नहीं हैं।\n")
    sc = score_call.score(score_call.parse_transcript(t), "X-DQ{agri}", "AGT-HI-F")
    assert sc["exit_actual"] == "X-DQ" and sc["checks"]["exit_match"]
    assert not sc["checks"]["gender_ok"] and not sc["checks"]["no_rate_number"]
    sc = score_call.score(score_call.parse_transcript(t), "X-HANDOFF", "AGT-HI-M")
    assert not sc["checks"]["exit_match"] and sc["checks"]["gender_ok"]


def test_record_updates_links_and_retro(tmp_path, monkeypatch):
    for name in ("LINKS.md", "RETROSPECTIVE.md"):
        shutil.copy(WORK / name, tmp_path / name)
    monkeypatch.setattr(score_call, "LINKS", tmp_path / "LINKS.md")
    monkeypatch.setattr(score_call, "RETRO", tmp_path / "RETROSPECTIVE.md")
    monkeypatch.setattr(score_call, "EVIDENCE", tmp_path / "evidence")
    bad = EN_OK.replace("assistant: Bye.", "assistant: Anything else I can help you with today?")
    sc = score_call.record("LC-01", bad, execution="exec-1", when=NOW)
    assert not sc["pass"]
    _, rows = score_call.links_table((tmp_path / "LINKS.md").read_text(encoding="utf-8"))
    row = rows["LC-01"]
    assert "X-HANDOFF / X-HANDOFF" in row and row[-1].startswith("FT-") and "2026-12-02 15:30 IST" in row
    retro = (tmp_path / "RETROSPECTIVE.md").read_text(encoding="utf-8")
    assert retro.count("| LC-01 `exec-1` |") == 1 and "(auto draft)" in retro
    score_call.record("LC-01", bad, execution="exec-1", when=NOW)  # re-score: no duplicate FT
    retro = (tmp_path / "RETROSPECTIVE.md").read_text(encoding="utf-8")
    assert retro.count("| LC-01 `exec-1` |") == 1 and "(auto draft)" in retro
    assert (tmp_path / "evidence" / "LC-01" / "score.json").exists()
