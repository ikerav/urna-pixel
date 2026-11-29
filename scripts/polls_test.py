"""Pruebas sin red: calendario, contrato, retirada de datos y lectura de estimaciones."""

from datetime import timedelta
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

import polls


def article():
    # Valores deliberadamente ajenos a una encuesta real.
    return """
        <p>El quinto estudio Gesop de The Adelaide Review.</p>
        <p>El <a>Partido Popular</a> alcanzaría el 13,2% de los votos y entre 10 y 16 escaños.</p>
        <p>El presidente del Gobierno y secretario general del PSOE, lograría el 13% de los sufragios y entre 11 y 14 diputados.</p>
        <p>Vox, liderado por su candidato, conseguiría el 16,5% de las papeletas y entre 5 y 17 escaños.</p>
        <p>La mayor subida corresponde a Frente Amplio, obtendría el 9% de los votos y entre 4 y 8 diputados.</p>
    """


class PollsTest(unittest.TestCase):
    def setUp(self):
        self.scratch = TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.directory = Path(self.scratch.name)
        for name in ("parties.json", "polls.json", "polls-extra.json"):
            shutil.copy2(polls.DATA / name, self.directory / name)
        self.path = self.directory / "polls-extra.json"
        self.record = dict(polls.adelaide(article()), id="prueba-cierre", kind="closing",
                           publishedAt="2026-11-29T20:00:00+01:00", publisher="Medio de pruebas",
                           sourceUrl="https://ejemplo.invalid/ficha")
        self.editorial = {"electionId": polls.ELECTION, "polls": [self.record]}
        self.feed = "https://datos.invalid/publicacion"
        self.calls = []

    def fetch(self, url, token=None):
        self.calls.append((url, token))
        return article() if url == polls.AU_ARTICLE else json.dumps(self.editorial)

    def run_at(self, when):
        return polls.run(when, directory=self.directory, fetch=self.fetch, feed=self.feed, token="secreto")

    def rows(self):
        return json.loads(self.path.read_text())["polls"]

    def test_embargo_removes_accidental_cache_and_defers_network(self):
        self.path.write_text(json.dumps(self.editorial))
        self.assertEqual(self.run_at(polls.CLOSE - timedelta(seconds=1)), 0)
        self.assertEqual(self.calls, [])
        self.assertEqual(self.rows(), [])

    def test_sources_at_21_and_provider_retractions(self):
        self.assertEqual(self.run_at(polls.CLOSE), 0)
        self.assertEqual(self.calls, [(polls.AU_ARTICLE, None), (self.feed, "secreto")])
        self.assertEqual(len(self.rows()), 2)
        au = next(r for r in self.rows() if r["id"] == polls.AU_ID)
        self.assertEqual(au["seats"]["PP"], [10, 16])
        self.assertEqual(au["voteShare"]["PP"], 13.2)
        self.editorial["polls"] = []
        self.run_at(polls.CLOSE)
        self.assertEqual([r["id"] for r in self.rows()], [polls.AU_ID])

    def test_future_stays_private_even_after_close(self):
        self.record["publishedAt"] = "2026-11-29T21:01:00+01:00"
        self.run_at(polls.CLOSE)
        self.assertEqual([r["id"] for r in self.rows()], [polls.AU_ID])

    def test_incorrect_election_and_script_url_rejected(self):
        self.editorial["electionId"] = "ES-G-2023-07-23"
        self.assertEqual(self.run_at(polls.CLOSE), 1)
        self.assertEqual(len(self.rows()), 1)
        self.editorial["electionId"] = polls.ELECTION
        self.record["sourceUrl"] = "javascript:alert(1)"
        self.assertEqual(self.run_at(polls.CLOSE), 1)
        self.assertEqual(len(self.rows()), 1)

    def test_forbids_secret_in_public_fields_and_insecure_http(self):
        self.record["note"] = "secreto"
        self.assertEqual(self.run_at(polls.CLOSE), 1)
        self.assertNotIn("secreto", self.path.read_text())
        with self.assertRaises(ValueError):
            polls.download("http://privado.invalid", "secreto")
        self.assertIsNone(polls.NoRedirect().redirect_request(None, None, 302, "", {}, "https://otro.invalid"))

    def test_real_exit_needs_same_day_fieldwork_and_valid_ranges(self):
        parties = {"PP", "PSOE", "FA", "VOX"}
        self.record.update(kind="exit")
        with self.assertRaises(ValueError):
            polls.validate(self.record, parties)
        self.record.update(fieldStart="2026-11-29", fieldEnd="2026-11-29")
        self.record["seats"] = {"PP": [26, 25]}
        with self.assertRaises(ValueError):
            polls.validate(self.record, parties)


if __name__ == "__main__":
    unittest.main()
