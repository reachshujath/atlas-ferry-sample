"""Regression tests for Before Delete. Run with python -m unittest test_reader."""

import json
import random
import unittest
from pathlib import Path

from before_delete import parse, preview, read_map


def link(value, name="target"):
    return {"name": name, "type": "object", "value": value}


def obj(number, *properties):
    return {"id": number, "properties": list(properties)}


def layer(*objects, name="Actors"):
    return {"type": "objectgroup", "name": name, "objects": list(objects)}


def document(*layers):
    return {"type": "map", "layers": list(layers)}


def index_of(data):
    return parse(json.dumps(data, ensure_ascii=False))


def edges(rows):
    return [(row["source"], row["property"], row["target"]) for row in rows]


class DependencyTests(unittest.TestCase):
    def test_nested_hidden_layers_and_nonobject_links(self):
        deep = layer(obj(7), name="Hatch")
        inner = {"type": "group", "name": "Vault", "layers": [deep]}
        outer = {"type": "group", "name": "Cave", "visible": False,
                 "properties": [link(7, "gate")], "layers": [inner]}
        art = {"type": "imagelayer", "name": "Background",
               "properties": [link(7, "anchor")]}
        actors = layer(obj(8, link(7, "destination")), name="Guardians")
        data = document(outer, art, actors)
        data["properties"] = [link(7, "spawn")]
        result = preview(index_of(data), [7])
        self.assertCountEqual(edges(result["broken"]), [
            (None, "spawn", 7), (None, "gate", 7),
            (None, "anchor", 7), (8, "destination", 7),
        ])
        paths = {r["property"]: r["path"] for r in result["broken"]}
        self.assertIn("Cave", paths["gate"])
        self.assertIn("Background", paths["anchor"])
        self.assertIn("Guardians", paths["destination"])
        self.assertEqual(result["existing"], [])
        json.dumps(result)

    def test_nested_source_path_and_forward_reference(self):
        actors = layer(obj(11, link(21)), name="Signals")
        inner = {"type": "group", "name": "East", "layers": [actors]}
        outer = {"type": "group", "name": "Floor", "layers": [inner]}
        data = document(outer, layer(obj(21), name="Targets"))
        result = preview(index_of(data), [21])
        self.assertEqual(edges(result["broken"]), [(11, "target", 21)])
        for part in ("Floor", "East", "Signals"):
            self.assertIn(part, result["broken"][0]["path"])
        self.assertEqual(result["existing"], [])

    def test_batch_deletion_separates_preexisting_and_unset(self):
        data = document(layer(
            obj(7, link(7, "self"), link(8, "pair")),
            obj(8, link(7, "pair")),
            obj(9, link(7), link(999, "old"), link(0, "unset")),
        ))
        index = index_of(data)
        result = preview(index, [8, 7])
        self.assertEqual(result["removed"], [7, 8])
        self.assertEqual(edges(result["broken"]), [(9, "target", 7)])
        self.assertEqual(edges(result["existing"]), [(9, "old", 999)])
        # A second preview on the same index must start from the original map.
        self.assertCountEqual(edges(preview(index, [7])["broken"]),
                              [(8, "pair", 7), (9, "target", 7)])

    def test_collision_geometry_and_other_numbers_do_not_count(self):
        collision = layer(obj(7), obj(8, link(7)))
        actor = obj(8, {"name": "cost", "type": "int", "value": 7},
                    {"name": "label", "type": "string", "value": "7"},
                    {"name": "untyped", "value": 7})
        actor["gid"] = 7
        data = document(layer(obj(7), actor))
        data["tilesets"] = [{"firstgid": 1,
                             "tiles": [{"id": 6, "objectgroup": collision}]}]
        result = preview(index_of(data), [7])
        self.assertEqual(result["broken"], [])
        self.assertEqual(result["existing"], [])

    def test_external_template_warns_and_preserves_explicit_overrides(self):
        for override in (False, True):
            with self.subTest(override=override):
                instance = {"id": 8, "template": "missing/guard.tx"}
                if override:
                    instance["properties"] = [link(7)]
                data = document(layer(obj(7), instance))
                result = preview(index_of(data), [7])
                self.assertIn("template", " ".join(result["warnings"]).lower())
                self.assertEqual(edges(result["broken"]),
                                 [(8, "target", 7)] if override else [])

    def test_class_members_have_unknown_types_without_project(self):
        custom = {"name": "metadata", "type": "class", "propertytype": "Guard",
                  "value": {"target": 7, "coins": 7}}
        data = document(layer(obj(7), obj(8, custom)))
        result = preview(index_of(data), [7])
        self.assertIn("class", " ".join(result["warnings"]).lower())
        self.assertEqual(result["broken"], [])

    def test_seeded_graphs_against_surviving_source_rule(self):
        rng = random.Random(7091)
        for case in range(100):
            with self.subTest(case=case):
                numbers = rng.sample(range(1, 300), rng.randint(2, 22))
                removed = rng.sample(numbers, rng.randint(1, len(numbers)))
                objects, expected = [], []
                for source in numbers:
                    fields = []
                    for i in range(rng.randint(0, 8)):
                        target = rng.choice(numbers + [0])
                        name = "link_{}".format(i)
                        fields.append(link(target, name))
                        if source not in removed and target in removed:
                            expected.append((source, name, target))
                    objects.append(obj(source, *fields))
                index = index_of(document(layer(*objects)))
                result = preview(index, removed)
                self.assertCountEqual(edges(result["broken"]), expected)
                self.assertEqual(result["existing"], [])
                self.assertEqual(result["removed"], sorted(removed))


class ValidationTests(unittest.TestCase):
    def test_json_and_map_structure(self):
        for raw in ('{', 'null', '[]', '{"type":"tileset","layers":[]}',
                    '{"type":"map","layers":[],"layers":[]}',
                    '{"type":"map","layers":[{"type":"objectgroup",'
                    '"objects":[{"id":7,"id":8}]}]}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse(raw)

    def test_file_reader_rejects_non_json(self):
        with self.assertRaises(ValueError):
            read_map(Path(__file__))

    def test_object_ids_are_positive_and_unique_across_layers(self):
        for invalid in ({}, obj(0), obj(-1), obj(7)):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                index_of(document(layer(obj(7)), layer(invalid, name="Others")))

    def test_invalid_object_links(self):
        for value in (-1, "7", 7.5, True, False, None, [], {}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                index_of(document(layer(obj(7), obj(8, link(value)))))

    def test_empty_and_unknown_selection(self):
        index = parse('{"type":"map","layers":[{"type":"objectgroup",'
                      '"objects":[{"id":7}]}]}')
        for selection in ([], [99], [7, 99]):
            with self.subTest(selection=selection), self.assertRaises(ValueError):
                preview(index, selection)


if __name__ == "__main__":
    unittest.main()
