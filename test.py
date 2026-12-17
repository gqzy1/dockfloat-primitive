"""Offline GenVM boundary and solver checks. Run python3 test.py."""
import sys
from types import SimpleNamespace as NS, ModuleType
from itertools import product, combinations
import json
import unittest
from unittest.mock import patch


class Return:
    def __init__(self, value):
        self.calldata = value


def vote(leader, validator):
    value = leader()
    if validator(Exception()) or not validator(Return(value)):
        raise ValueError("disagreement")
    return value


sdk = ModuleType("genlayer")
sdk.TreeMap = dict
sdk.gl = NS(Contract=object, message=NS(sender_address="owner"),
            public=NS(view=lambda f: f, write=lambda f: f),
            vm=NS(Return=Return, run_nondet_unsafe=vote), nondet=NS())
with patch.dict(sys.modules, {"genlayer": sdk}):
    import contract as c


sample = {"docks":{"Hill":6,"Port":5},"moves":["Three bikes arrived at Port from Hill.","Port sent five bikes back to Hill."]}
rows = [["Hill","Port",3],["Port","Hill",5]]


class Tests(unittest.TestCase):
    def setUp(self):
        self.app = c.DockFloat()
        self.app.records = {}
        sdk.gl.message.sender_address = "owner"

    def send(self, first, second):
        replies = iter([first, second])
        sdk.gl.nondet.exec_prompt = lambda *a, **k: {"rows": next(replies)}
        self.app.replay("demo1", json.dumps(sample))

    def test_disagreement(self):
        with self.assertRaises(ValueError):
            self.send(rows, rows[::-1])
        self.assertFalse(self.app.records)

    def test_malformed(self):
        for bad in [None, [], [None]*len(rows), [["Port","Hill",True]]*2]:
            with self.assertRaises(Exception):
                self.send(bad, bad)
            self.assertFalse(self.app.records)

    def test_record(self):
        self.send(rows, rows)
        result = json.loads(self.app.get("OWNER", "demo1"))["result"]
        self.assertEqual(result["fleet_min"], 5)
        with self.assertRaises(Exception):
            self.send(rows, rows)
        sdk.gl.message.sender_address = "other"
        self.assertEqual(self.app.get("other", "demo1"), "")
        self.send(rows, rows)
        self.assertEqual(len(self.app.records), 2)

    def test_every_three_move_trace(self):
        for caps in product(range(1, 5), repeat=2):
            d = {"docks": dict(zip("AB", caps))}
            starts = list(product(*(range(n+1) for n in caps)))
            for trace in product((-2, -1, 1, 2), repeat=3):
                moves = [["A","B",v] if v > 0 else ["B","A",-v] for v in trace]
                valid = []
                for a, b in starts:
                    for v in trace:
                        a, b = a-v, b+v
                        if not (0 <= a <= caps[0] and 0 <= b <= caps[1]):
                            break
                    else:
                        valid.append(a+b)
                r = c.envelope(d, moves)
                self.assertEqual(r["feasible"], bool(valid))
                if valid:
                    self.assertEqual((r["fleet_min"], r["fleet_max"]),
                                     (min(valid), max(valid)))


if __name__ == "__main__":
    unittest.main()
