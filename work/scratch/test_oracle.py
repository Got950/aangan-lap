"""pytest: oracle expected exits for scenarios.yaml + invariants."""
from pathlib import Path

import pytest
import yaml

from oracle import evaluate

SCEN = yaml.safe_load((Path(__file__).parent / "scenarios.yaml").read_text(encoding="utf-8"))


def to_turns(raw):
    out = []
    for turn in raw:
        evs = []
        for e in turn:
            d = {"field": e[0], "value": e[1]}
            if len(e) > 2:
                d["conf"] = e[2]
            if len(e) > 3:
                d["confirm"] = e[3]
            evs.append(d)
        out.append(evs)
    return out


@pytest.mark.parametrize("sid", sorted(SCEN))
def test_scenario(sid):
    s = SCEN[sid]
    r = evaluate(to_turns(s["turns"]))
    assert r.exit == s["expect"], (sid, r)
    if "reason" in s:
        assert r.reason == s["reason"], (sid, r)
    if r.exit == "X-HANDOFF":  # I-1
        assert r.answered == 7


def test_med_never_adverse():  # I-5: unconfirmed MED value never yields an adverse exit
    for f, v in [("property", "agricultural"), ("docs", "no"), ("income", "cash"), ("tenure_months", 12)]:
        r = evaluate([[{"field": "identity", "value": "CONFIRMED"}], [{"field": f, "value": v, "conf": "MED"}]])
        assert r.exit == "CONTINUE", (f, r)


def test_cap_boundary_strict():
    base = [[{"field": "identity", "value": "CONFIRMED"}]]
    assert evaluate(base + [[{"field": "amount", "value": 7_500_000}], [{"field": "cap", "value": "decline"}]]).exit == "CONTINUE"
    assert evaluate(base + [[{"field": "amount", "value": 7_500_001}], [{"field": "cap", "value": "decline"}]]).exit == "X-CAP-DECLINED"


def test_tenure_bounds_inclusive():
    for m, ok in [(35, False), (36, True), (180, True), (181, False)]:
        r = evaluate([[{"field": "identity", "value": "CONFIRMED"}], [{"field": "tenure_months", "value": m}]])
        assert (r.exit == "CONTINUE") is ok, m


def test_no_handoff_without_identity():
    turns = to_turns(SCEN["T-01"]["turns"])[1:]
    assert evaluate(turns).exit == "CONTINUE"
