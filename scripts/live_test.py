"""Pruebas locales del contrato. Los valores sintéticos nunca se publican."""
import copy
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest
from unittest.mock import patch
import live

DAY = datetime(2026, 11, 29, 13, 15, tzinfo=timezone.utc)
NIGHT = datetime(2026, 11, 29, 20, 15, tzinfo=timezone.utc)
EXAMPLE = {"disponible": True, "nacional": {"escrutado": 1.0, "filas": [
    {"id": "candidatura-de-prueba", "votos": 25, "escanos": 1, "pct": 62.5}]}}


class FeedTests(unittest.TestCase):
    def test_waiting_matches_observed_public_document(self):
        self.assertEqual(live.public_data({"disponible": False}), live.waiting(live.PUBLIC))

    def test_advances_are_preserved_and_results_require_release(self):
        snap = live.public_data({"disponible": True, "nacional": {"avance1": 42.8}})
        live.enforce_release(snap, DAY)
        self.assertEqual(snap["national"]["advances"], [{"time": "14:00", "percent": 42.8}])
        with self.assertRaises(ValueError):
            live.enforce_release(live.public_data(EXAMPLE), DAY)

    def test_invalid_snapshots_do_not_overwrite_a_valid_file(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "live.json"
            live.refresh(path, NIGHT, lambda _: EXAMPLE)
            saved = path.read_bytes()
            for bad in ({"disponible": False}, {"disponible": True, "campo": 1},
                        {"disponible": True, "nacional": {"avance1": 42.8}},
                        {**EXAMPLE, "demo": True}, {**EXAMPLE, "camara": "Senado"},
                        {**EXAMPLE, "eleccion": "Congreso 2023"}, {**EXAMPLE, "provincias": {"xx": {}}}):
                with self.assertRaises(ValueError):
                    live.refresh(path, NIGHT, lambda _: bad)
                self.assertEqual(path.read_bytes(), saved)
            live.refresh(path, NIGHT, lambda _: EXAMPLE)
            self.assertEqual(saved, path.read_bytes())
            self.assertEqual(json.loads(saved)["timestampKind"], "received")

    def test_color_vivo_contract_includes_52_provinces_and_immutable_batches(self):
        manifest = {"election": "congreso-2026-11", "seq": 1, "phase": "results", "official": True,
                    "base": live.API + "1/", "embargo": False, "generated_at": NIGHT.isoformat()}
        def read(url, key):
            if url.endswith("manifest.json"):
                return manifest
            province = "/prov/" in url
            code = Path(url).stem if province else "00"
            return {"scope": {"type": "prov" if province else "es", "code": code},
                    "seq": 1, "official": True, "source": "Prueba local", "counted": {"pct": 1},
                    "turnout": {"advance_1_pct": 0, "advance_2_pct": 53.1},
                    "results": [{"acronym": "PRUEBA", "votes": 10, "pct": 50, "seats": 1}]}
        with patch.object(live, "fetch", side_effect=read) as transport:
            snapshot = live.color_data("solo-prueba", {})
            self.assertEqual(len(snapshot["provinces"]), 52)
            self.assertEqual(transport.call_count, 54)
            second = live.color_data("solo-prueba", snapshot)
            self.assertEqual(transport.call_count, 55)
            self.assertEqual(second, snapshot)
            live.enforce_release(snapshot, NIGHT)
            manifest["embargo"] = True
            with self.assertRaises(ValueError):
                live.color_data("solo-prueba", snapshot)

    def test_bad_numbers_and_false_geography(self):
        with self.assertRaises(ValueError):
            live.public_data({**EXAMPLE, "provincias": {"99": {}}})
        sample = copy.deepcopy(EXAMPLE)
        for v in (float("nan"), 105, -1, True):
            sample["nacional"]["escrutado"] = v
            with self.assertRaises(ValueError):
                live.public_data(sample)


if __name__ == "__main__":
    unittest.main()
