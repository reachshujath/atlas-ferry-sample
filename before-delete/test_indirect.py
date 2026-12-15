"""Run beside before_delete.py with python -m unittest test_indirect."""

import json
import random
import unittest
from collections import deque

from before_delete import parse, preview


def link(name, target):
    return {"type": "object", "name": name, "value": target}


def as_map(graph):
    objects = []
    for source, targets in graph.items():
        props = [link("way_{}".format(i), target)
                 for i, target in enumerate(targets)]
        objects.append({"id": source, "properties": props})
    return {"type": "map", "layers": [
        {"name": "Routes", "type": "objectgroup", "objects": objects}
    ]}


def forward_oracle(graph, removed):
    """Walk outwards from each survivor, stopping at its nearest deletion."""
    expected = {}
    for start in graph:
        if start in removed:
            continue
        seen = {start}
        todo = deque([(start, 0)])
        while todo:
            current, hops = todo.popleft()
            if current in removed:
                if hops >= 2:
                    expected[start] = hops
                break
            for neighbor in graph.get(current, ()):
                if neighbor not in seen and neighbor in graph:
                    seen.add(neighbor)
                    todo.append((neighbor, hops + 1))
    return expected


class IndirectTests(unittest.TestCase):
    def check_report(self, data, removed, expected):
        report = preview(parse(json.dumps(data)), sorted(removed))
        rows = report["indirect"]
        self.assertIsInstance(rows, list)
        self.assertCountEqual([r["source"] for r in rows], list(expected))
        direct = {r["source"] for r in report["broken"]}
        for row in rows:
            source = row["source"]
            self.assertNotIn(source, removed)
            self.assertNotIn(source, direct)
            self.assertIs(type(row["distance"]), int)
            self.assertEqual(row["distance"], expected[source])
            self.assertIs(type(row["target"]), int)
            self.assertIsInstance(row["path"], str)
            self.assertIsInstance(row["property"], str)
        return report

    def test_cycle_with_exit_and_disconnected_loop(self):
        graph = {1: [2], 2: [3], 3: [1, 4], 4: [], 5: [6], 6: [5]}
        self.check_report(as_map(graph), {4}, {1: 3, 2: 2})

    def test_map_and_layer_owners_are_never_indirect_objects(self):
        data = as_map({1: [2], 2: [3], 3: []})
        data["properties"] = [link("spawn", 2), link("end", 3)]
        data["layers"][0]["properties"] = [link("anchor", 2)]
        report = self.check_report(data, {3}, {1: 2})
        self.assertCountEqual([r["source"] for r in report["broken"]], [2, None])

    def test_self_edges_unset_and_missing_targets(self):
        graph = {1: [1], 2: [0, 2, 3], 3: [3, 4], 4: [4], 5: [999, 2]}
        self.check_report(as_map(graph), {4}, {2: 2, 5: 3})

    def test_nearest_of_multiple_removals_and_direct_exclusion(self):
        # 1 reaches 7 in three hops and 8 in two. 2 has a direct loss
        # even though it also reaches a deletion along a longer path.
        graph = {1: [3, 2], 2: [3, 8], 3: [4], 4: [7], 5: [1],
                 6: [2, 4, 4], 7: [8], 8: [7]}
        self.check_report(as_map(graph), {7, 8}, {1: 2, 3: 2, 5: 3, 6: 2})

    def test_500_seeded_graphs(self):
        rng = random.Random(217031)
        for case in range(500):
            ids = rng.sample(range(1, 300), rng.randint(1, 20))
            removed = set(rng.sample(ids, rng.randint(1, min(4, len(ids)))))
            graph = {i: rng.choices(ids + [0, 999], k=rng.randint(0, 5))
                     for i in ids}
            with self.subTest(case=case, removed=sorted(removed)):
                self.check_report(as_map(graph), removed, forward_oracle(graph, removed))


if __name__ == "__main__":
    unittest.main()
