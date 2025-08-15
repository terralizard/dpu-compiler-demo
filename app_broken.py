# app_broken.py
"""
A tiny "rule compiler" that reads JSON rules and produces a normalized
match-action table structure.

EXPECTED BEHAVIOR (what the tests assume):
- Input JSON is a list of rule dicts:
  {"name": str, "match": {...}, "action": "forward"|"drop", "out_port": int?}
- "vlan" in match should be coerced to int if string (e.g., "200" -> 200).
- Valid actions: "forward" requires an "out_port"; "drop" must NOT have an out_port.
- Unknown actions must raise ValueError.
- Missing required fields (name/match/action) must raise ValueError.
- Preserve input rule order in the compiled output.
"""

import json

def load_rules(path: str):
    with open(path, "r") as f:
        return json.load(f)

def _normalize_vlan(match: dict) -> dict:
    # BUG: does not coerce string VLAN to int
    if "vlan" in match:
        vlan = match["vlan"]
        if isinstance(vlan, str) and vlan.isdigit():
            match["vlan"] = int(vlan)
        else:
            # silently leave as string (BUG)
            match["vlan"] = vlan
    return match

def _validate_action(rule: dict):
    # BUG: "drop" incorrectly mapped and no validation on out_port
    action = rule.get("action")
    if action == "forward":
        # forward without checking out_port (BUG)
        return "forward"
    elif action == "drop":
        # WRONG: map drop to forward (BUG)
        return "drop"
    else:
        # BUG: do not raise on unknown action, just return it
        raise ValueError

def compile_rules(rules: list[dict]) -> list[dict]:
    compiled = []
    for r in rules:
        # BUG: missing required key checks (name/match/action)
        
        if "name" not in r:
            raise ValueError("Missing required field: name")
        if "action" not in r:
            raise ValueError("Missing required field: action")
        if "match" not in r:
            raise ValueError("Missing required field: match")
        name = r.get("name")
        match = r.get("match", {})
        action = _validate_action(r)

        match = _normalize_vlan(match)

        # BUG: no structural normalization; pass through even if invalid
        compiled.append({
            "name": name,
            "match": match,
            "action": action,
            "out_port": r.get("out_port", None),
        })
    return compiled
