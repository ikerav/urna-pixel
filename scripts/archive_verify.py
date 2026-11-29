"""Comprueba la coherencia interna y las cifras de control del BOE del 23J."""

from collections import Counter
from pathlib import Path
import json


def verify():
    path = Path(__file__).resolve().parents[1] / "data" / "archive-2023.json"
    with path.open(encoding="utf-8") as stream:
        archive = json.load(stream)
    assert archive["electionId"] == "ES-G-2023-07-23"
    national = archive["national"]
    provinces = archive["provinces"]
    assert set(provinces) == {f"{n:02d}" for n in range(1, 53)}
    assert national["totals"] == {
        "census": 37469458, "voters": 24952447, "valid": 24688087,
        "candidates": 24487414, "blank": 200673, "null": 264360,
    }
    seats = Counter()
    votes = Counter()
    totals = Counter()
    for code, area in [*provinces.items(), ("ES", national)]:
        tally = area["totals"]
        candidates = area["parties"]
        assert len({r["id"] for r in candidates}) == len(candidates), code
        assert tally["voters"] == tally["valid"] + tally["null"], code
        assert tally["valid"] == tally["candidates"] + tally["blank"], code
        assert tally["candidates"] == sum(r["votes"] for r in candidates), code
        assert area["seats"] == sum(r["seats"] for r in candidates), code
        assert area["turnout"] == round(100 * tally["voters"] / tally["census"], 2), code
        for row in candidates:
            assert row["pct"] == round(100 * row["votes"] / tally["valid"], 2), code
            if code != "ES":
                votes[row["id"]] += row["votes"]
                seats[row["id"]] += row["seats"]
        if code != "ES":
            totals.update(tally)
    assert totals == national["totals"]
    assert votes == {r["id"]: r["votes"] for r in national["parties"]}
    assert seats == {r["id"]: r["seats"] for r in national["parties"]}
    assert +seats == {
        "PP": 137, "PSOE": 121, "VOX": 33, "SUMAR": 31, "ERC": 7, "JUNTS": 7,
        "BILDU": 6, "PNV": 5, "BNG": 1, "CC": 1, "UPN": 1,
    }
    assert sum(seats.values()) == 350
    print("23J confirmado: las 52 circunscripciones, votos, censo y 350 escaños cuadran.")


if __name__ == "__main__":
    verify()
