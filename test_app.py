# test_app.py
import unittest
import json
from app_broken import load_rules, compile_rules

class TestRuleCompiler(unittest.TestCase):

    def setUp(self):
        with open("rules.json", "r") as f:
            self.raw = json.load(f)

    def test_preserves_order(self):
        compiled = compile_rules(self.raw)
        names = [r["name"] for r in compiled]
        self.assertEqual(names, ["drop_vlan_200", "fwd_web"])

    def test_vlan_coercion(self):
        # rule 0 has vlan "200" as a string in our sample — should be coerced to int 200
        compiled = compile_rules(self.raw)
        self.assertIsInstance(compiled[0]["match"]["vlan"], int)
        self.assertEqual(compiled[0]["match"]["vlan"], 200)

    def test_drop_has_no_out_port(self):
        compiled = compile_rules(self.raw)
        drop_rule = compiled[0]
        self.assertEqual(drop_rule["action"], "drop")
        self.assertIsNone(drop_rule["out_port"])

    def test_forward_requires_out_port(self):
        compiled = compile_rules(self.raw)
        fwd_rule = compiled[1]
        self.assertEqual(fwd_rule["action"], "forward")
        self.assertIsNotNone(fwd_rule["out_port"])

    def test_unknown_action_raises(self):
        bad = [{"name":"bad","match":{},"action":"teleport"}]
        with self.assertRaises(ValueError):
            compile_rules(bad)

    def test_missing_required_keys_raises(self):
        # missing 'action'
        bad = [{"name":"x", "match": {}}]
        with self.assertRaises(ValueError):
            compile_rules(bad)

        # missing 'name'
        bad2 = [{"match": {}, "action":"drop"}]
        with self.assertRaises(ValueError):
            compile_rules(bad2)

        # missing 'match'
        bad3 = [{"name":"x", "action":"drop"}]
        with self.assertRaises(ValueError):
            compile_rules(bad3)

if __name__ == "__main__":
    unittest.main(verbosity=2)
