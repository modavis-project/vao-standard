# SPDX-License-Identifier: Apache-2.0
"""Core 0.6 fixture for a string instrument with movable bridges."""

from __future__ import annotations

import copy
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest
import warnings

from pyshacl import validate as shacl_validate
from rdflib import Dataset


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Tools"))

import vao06  # noqa: E402
import vao06_rdf  # noqa: E402
import vao06_runtime  # noqa: E402


WORKSPACE = ROOT / "Fixtures/VAO06/workspaces/koto"
STATE = "urn:vao:fixture:koto:state:speaking-length:"
STATUSES = {"published", "computed", "fitted", "assumed"}


class VAO06KotoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(
            (WORKSPACE / vao06.MANIFEST_NAME).read_text(encoding="utf-8")
        )
        data = WORKSPACE / "payload/data"
        cls.parameters = json.loads(
            (data / "koto-parameters.json").read_text(encoding="utf-8")
        )
        cls.inputs = json.loads(
            (data / "body-model-inputs.json").read_text(encoding="utf-8")
        )
        with (data / "body-resonances.csv").open(encoding="utf-8", newline="") as file:
            cls.resonances = list(csv.DictReader(file))

    def test_workspace_is_valid_and_packs_deterministically(self) -> None:
        report = vao06.validate(WORKSPACE)
        self.assertTrue(report["valid"], report["errors"])
        with tempfile.TemporaryDirectory() as temporary:
            first = Path(temporary) / "first.vao"
            second = Path(temporary) / "second.vao"
            vao06.pack_workspace(WORKSPACE, first)
            vao06.pack_workspace(WORKSPACE, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            report = vao06.validate(first)
            self.assertTrue(report["valid"], report["errors"])

    def test_every_string_reaches_the_body_through_its_own_bridge(self) -> None:
        system = self.manifest["physicalSystem"]
        owner = {port["id"]: port["componentId"] for port in system["ports"]}
        links = {
            owner[item["sourcePortId"]]: owner[item["targetPortId"]]
            for item in system["connections"]
        }
        self.assertEqual(26, len(links))
        self.assertTrue(all(item["bidirectional"] for item in system["connections"]))
        for number in range(1, 14):
            bridge = links[f"urn:vao:fixture:koto:physical:string:{number}"]
            self.assertEqual(f"urn:vao:fixture:koto:physical:bridge:{number}", bridge)
            self.assertEqual("urn:vao:fixture:koto:physical:body", links[bridge])

    def test_bridge_positions_follow_from_each_tuning(self) -> None:
        values = {item["id"]: item["value"] for item in self.parameters["parameters"]}
        speed = (values["string-tension"] / values["string-linear-density"]) ** 0.5
        transitions = {
            item["id"].rsplit(":", 1)[1]: item["actions"]
            for item in self.manifest["interactionModel"]["transitions"]
        }
        for tuning in self.manifest["playable"]["tuningMaps"]:
            name = tuning["id"].rsplit(":", 1)[1]
            lengths = {
                action["targetId"]: action["value"]
                for action in transitions[f"set-{name}"]
            }
            for entry in tuning["entries"]:
                length = lengths[f"{STATE}{entry['key']}"]
                self.assertAlmostEqual(
                    speed / (2 * entry["targetFrequencyHz"]), length, delta=1e-4
                )

    def test_traces_execute_and_detect_a_wrong_bridge(self) -> None:
        for trace in self.manifest["runtime"]["conformanceTraces"]:
            self.assertEqual([], vao06_runtime.verify_trace(self.manifest, trace))
        changed = copy.deepcopy(self.manifest["runtime"]["conformanceTraces"][0])
        changed["expected"]["state"][f"{STATE}3"] = 0.8504
        self.assertTrue(vao06_runtime.verify_trace(self.manifest, changed))

    def test_every_value_states_where_it_comes_from(self) -> None:
        sources = self.parameters["sources"]
        self.assertEqual(STATUSES, set(self.parameters["statusTerms"]))
        for item in self.parameters["parameters"] + self.inputs["inputs"]:
            self.assertIn(item["status"], STATUSES)
            self.assertEqual(item["status"] == "published", "source" in item)
            if "source" in item:
                self.assertIn(item["source"], sources)

    def test_observations_match_the_computed_table(self) -> None:
        frequencies = [float(row["frequency_hz"]) for row in self.resonances]
        self.assertEqual(sorted(frequencies), frequencies)
        for row, item in zip(
            self.resonances, self.manifest["scientific"]["observations"]
        ):
            self.assertIn("simulated", item["qualityFlags"])
            self.assertAlmostEqual(
                float(row["frequency_hz"]), item["result"]["value"], delta=0.051
            )

    def test_linked_data_projection(self) -> None:
        self.assertEqual(
            self.manifest,
            vao06_rdf.inverse_projection(vao06_rdf.project_jsonld(self.manifest)),
        )
        projected = vao06_rdf.project_offline_jsonld(self.manifest)
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=DeprecationWarning)
            graph = Dataset().parse(data=json.dumps(projected), format="json-ld")
            conforms, _, report = shacl_validate(
                graph,
                shacl_graph=str(ROOT / "Schemas/vao-shapes-0.6.0.ttl"),
                ont_graph=str(ROOT / "Schemas/vao-vocabulary-0.6.0.ttl"),
                inference="rdfs",
            )
        self.assertTrue(conforms, report)


if __name__ == "__main__":
    unittest.main()
