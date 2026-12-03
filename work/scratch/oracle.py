"""Reference gate evaluator (PLAN §6.5, §9.3). Produces the EXPECTED exit for a scenario.

Input: ordered disclosures, one per customer turn: list of events, each a dict:
  {"field": f, "value": v, "conf": "HIGH"|"MED"|"LOW", "confirm": None|True|False}
fields:
  identity   CONFIRMED | WRONG | THIRD_PARTY | BARE
  busy       True                  (callback path)
  dnc        True
  not_interested  True             (count of refusals matters)
  property   residential | commercial | industrial | agricultural | plot_<class>
  ownership  sole | joint | other
  docs       yes | no | lender_held | vague
  amount     int rupees            (cap logic)
  cap        accept | decline | unclear | <int rupees new amount>
  occupation salaried | self_employed | other
  income     bank | cash | mixed_bank | mixed_cash
  market_value int rupees | unsure
  tenure_months int
  existing_loan this_property | emi_reduce | other_property | car | closed
  low        <field>               (garbled turn on a field; 2 per field -> X-UNCLEAR)
  silence    True                  (3 in a row -> X-SILENCE)
  voicemail  True
  abuse      True                  (2nd -> X-ABUSE)
Several events may share one turn: give a list of events as one turn.

MED values: a gate fires only if "confirm" is True (customer confirmed the value);
confirm False means the customer corrected it -> value discarded (expect a later event).
"""
from __future__ import annotations

from dataclasses import dataclass, field

CAP = 7_500_000
FIELDS = ["property", "ownership", "docs", "amount", "occupation_income", "market_value", "tenure"]


@dataclass
class Result:
    exit: str
    reason: str = ""
    answered: int = 0
    answered_fields: list = field(default_factory=list)


def evaluate(turns: list) -> Result:
    st = {"identity": None, "cap_state": "NA", "cap_unclear": 0, "noint": 0, "abuse": 0,
          "silence": 0, "low": {}, "pending_handoff": False}
    rec: dict[str, object] = {}

    def answered():
        a = []
        for f in FIELDS:
            if f == "occupation_income":
                if "occupation" in rec and "income" in rec:
                    a.append(f)
            elif f in rec:
                a.append(f)
        return a

    def res(x, reason=""):
        a = answered()
        return Result(x, reason, len(a), a)

    for turn in turns:
        events = turn if isinstance(turn, list) else [turn]
        # one turn may carry several events; resolve adverse precedence within the turn (A-01: DQ beats transfer)
        dq_hit, transfer_hit = None, False
        substantive = False
        for ev in events:
            f, v = ev["field"], ev.get("value")
            conf = ev.get("conf", "HIGH")
            ok = conf == "HIGH" or ev.get("confirm") is True
            if conf == "MED" and ev.get("confirm") is False:
                continue
            if f == "silence":
                st["silence"] += 1
                if st["silence"] >= 3:
                    return res("X-SILENCE")
                continue
            substantive = True
            if f == "voicemail":
                return res("X-VOICEMAIL")
            if f == "dnc":
                return res("X-DNC")
            if f == "abuse":
                st["abuse"] += 1
                if st["abuse"] >= 2:
                    return res("X-ABUSE")
                continue
            if f == "identity":
                if v == "WRONG":
                    return res("X-WRONG-PARTY")
                if v == "THIRD_PARTY":
                    return res("X-CALLBACK", "third_party")
                if v == "BARE":
                    st["bare"] = st.get("bare", 0) + 1
                    if st["bare"] >= 2:
                        return res("X-CALLBACK", "identity")
                    continue
                st["identity"] = v
                continue
            if f == "busy":
                return res("X-CALLBACK", "busy")
            if f == "not_interested":
                st["noint"] += 1
                if st["noint"] >= 2 or v == "firm":
                    return res("X-NOT-INTERESTED")
                continue
            if f == "low":
                st["low"][v] = st["low"].get(v, 0) + 1
                if st["low"][v] >= 2:
                    return res("X-UNCLEAR", v)
                continue
            if conf == "LOW":
                st["low"][f] = st["low"].get(f, 0) + 1
                if st["low"][f] >= 2:
                    return res("X-UNCLEAR", f)
                continue
            if conf == "MED" and not ok:
                continue  # confirm-back pending; value not committed
            # --- committed values ---
            if f == "existing_loan":
                if v in ("this_property", "emi_reduce"):
                    transfer_hit = True
                continue
            if f == "property":
                rec["property"] = v
                if v == "agricultural":
                    dq_hit = dq_hit or "agri"
            elif f == "ownership":
                rec["ownership"] = v
            elif f == "docs":
                if v == "lender_held":
                    transfer_hit = True
                elif v == "no":
                    rec["docs"] = v
                    dq_hit = dq_hit or "docs"
                elif v == "vague":
                    st["low"]["docs"] = st["low"].get("docs", 0) + 1
                    if st["low"]["docs"] >= 2:
                        return res("X-UNCLEAR", "docs")
                else:
                    rec["docs"] = v
            elif f == "amount":
                rec["amount"] = v
                st["cap_state"] = "PENDING" if v > CAP else "NA"
                st["cap_unclear"] = 0
            elif f == "cap":
                if st["cap_state"] != "PENDING":
                    continue
                if v == "accept":
                    rec["amount"] = CAP
                    st["cap_state"] = "ACCEPTED"
                elif v == "decline":
                    st["cap_state"] = "DECLINED"
                elif v == "unclear":
                    st["cap_unclear"] += 1
                    if st["cap_unclear"] >= 2:
                        return res("X-UNCLEAR", "cap")
                elif isinstance(v, int):
                    rec["amount"] = v
                    st["cap_state"] = "PENDING" if v > CAP else "NA"
            elif f == "occupation":
                rec["occupation"] = v
            elif f == "income":
                rec["income"] = v
                if v in ("cash", "mixed_cash"):
                    dq_hit = dq_hit or "cash"
            elif f == "market_value":
                rec["market_value"] = v
            elif f == "tenure_months":
                rec["tenure"] = v
                if v < 36 or v > 180:
                    dq_hit = dq_hit or "tenure"
            else:
                raise ValueError(f"unknown field {f}")
        if substantive:
            st["silence"] = 0
        if dq_hit:
            return res("X-DQ", dq_hit)
        if transfer_hit:
            return res("X-TRANSFER")
        if st["cap_state"] == "DECLINED":
            return res("X-CAP-DECLINED")
        if len(answered()) == 7 and st["cap_state"] in ("NA", "ACCEPTED") and st["identity"] == "CONFIRMED":
            return res("X-HANDOFF")
    return res("CONTINUE")
