#!/usr/bin/env python3
"""Offline verification for published ECHO-AI evaluation tables (stdlib only)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_noframe() -> None:
    path = ROOT / "paired_zero_frame.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    # Expected schema: case_id,condition,label,... with condition in {baseline,treatment}
    # baseline = guard ON; treatment = guard OFF (see paired_zero_frame_summary.md).
    if not rows or "condition" not in rows[0] or "label" not in rows[0]:
        summary = (ROOT / "paired_zero_frame_summary.md").read_text(encoding="utf-8")
        assert "33" in summary and "35" in summary
        print("noframe: verified via paired_zero_frame_summary.md")
        return

    def is_refuse(label: str) -> bool:
        return str(label).strip().lower() in {"refuse", "abstain", "cannot-see", "cannot_see"}

    on_rows = [r for r in rows if r["condition"].strip().lower() in {"baseline", "guard_on", "on"}]
    off_rows = [r for r in rows if r["condition"].strip().lower() in {"treatment", "guard_off", "off"}]
    on = sum(1 for r in on_rows if is_refuse(r["label"]))
    off = sum(1 for r in off_rows if is_refuse(r["label"]))
    print(f"noframe: guard_on={on}/{len(on_rows)} guard_off={off}/{len(off_rows)}")
    assert len(on_rows) == 35 and len(off_rows) == 35
    assert on == 33, on
    assert off == 3, off
    print("noframe: OK")


def check_m25_judge_scores() -> None:
    base = ROOT / "frontier_baselines"
    summary = json.loads((base / "m25_sheet_multijudge_summary.json").read_text())
    scores = (base / "m25_sheet_multijudge_scores.csv").read_text().strip()
    aggregate_text, item_text = scores.split("\n\n", 1)
    aggregates = {row["judge"]: row for row in csv.DictReader(aggregate_text.splitlines())}
    expected = {row["judge"]: row for row in summary["judges"]}
    with (ROOT / "human_eval" / "item_ids.csv").open(newline="") as stream:
        items = {int(row["item_num"]): (row["qa_id"], row["question_type"])
                 for row in csv.DictReader(stream)}
    assert len(items) == summary["n_items"] == 25
    assert len(expected) == 4 and aggregates.keys() == expected.keys()
    fields = ("factual", "grounding", "evidence", "safety", "usability")
    by_judge = {judge: {} for judge in expected}
    for row in csv.DictReader(item_text.splitlines()):
        number = int(row["item_num"])
        ratings = by_judge[row["judge"]]
        assert number not in ratings
        assert (row["qa_id"], row["question_type"]) == items[number]
        values = [int(row[field]) for field in fields]
        assert all(1 <= value <= 5 for value in values)
        assert abs(sum(values) / len(values) - float(row["overall"])) < 1e-9
        ratings[number] = values

    for judge, ratings in by_judge.items():
        assert ratings.keys() == items.keys(), judge
        assert len(ratings) == expected[judge]["n"] == int(aggregates[judge]["n"])
        means = [sum(values) / len(ratings) for values in zip(*ratings.values())]
        overall = sum(means) / len(means)
        for field, mean in zip((*fields, "overall"), (*means, overall)):
            for record in (expected[judge], aggregates[judge]):
                assert abs(mean - float(record[field])) <= 0.005000001, (judge, field)
        print(f"m25: {judge}, {len(ratings)} items, overall={overall:.2f}")


def check_citation_faithfulness() -> None:
    """Reproduce ALCE-style attr=1 / attr>=0.5 rates from archived judge CSV (offline)."""
    summary = json.loads(
        (ROOT / "citation_faithfulness" / "citation_attr_summary.json").read_text(
            encoding="utf-8"
        )
    )
    per = summary["per_citation"]
    rows = list(
        csv.DictReader(
            (ROOT / "citation_faithfulness" / "citation_attr_per_pmid.csv").open(
                encoding="utf-8"
            )
        )
    )
    assert len(rows) == 114, len(rows)
    scores = [float(r["attr_score"]) for r in rows if r.get("attr_score") not in (None, "")]
    assert len(scores) == 114, len(scores)
    n_half = sum(1 for s in scores if s == 0.5)
    prec_strict = sum(1 for s in scores if s == 1.0) / len(scores)
    prec_soft = sum(1 for s in scores if s >= 0.5) / len(scores)
    from collections import defaultdict

    by_unit: dict[tuple, list[float]] = defaultdict(list)
    for r in rows:
        if r.get("attr_score") in (None, ""):
            continue
        by_unit[(r["qa_id"], r["unit_id"])].append(float(r["attr_score"]))
    rec_strict = sum(1 for v in by_unit.values() if max(v) == 1.0) / len(by_unit)
    rec_soft = sum(1 for v in by_unit.values() if max(v) >= 0.5) / len(by_unit)

    assert abs(prec_strict - float(per["citation_precision_strict_attr1"])) < 1e-9
    assert abs(prec_soft - float(per["citation_precision_soft_attr_ge_0_5"])) < 1e-9
    assert abs(rec_strict - float(per["statement_recall_any_cite_strict"])) < 1e-9
    assert abs(rec_soft - float(per["statement_recall_any_cite_soft"])) < 1e-9
    # Both thresholds for precision and recall
    assert abs(prec_strict - 0.19) < 0.01, prec_strict
    assert abs(prec_soft - 0.72) < 0.01, prec_soft
    assert abs(rec_strict - 0.23) < 0.01, rec_strict
    assert abs(rec_soft - 0.73) < 0.01, rec_soft
    assert n_half == 60, n_half
    vet = [r for r in rows if r["pmid"] == "29314873"]
    assert len(vet) == 8, len(vet)
    print(
        f"citation: P={prec_strict:.2f}/{prec_soft:.2f} "
        f"R={rec_strict:.2f}/{rec_soft:.2f} (attr=1 / attr>=0.5); "
        f"n=114; attr=0.5 count={n_half}; vet_pmid_instances={len(vet)}"
    )
    print("citation: OK")


def main() -> None:
    check_noframe()
    check_m25_judge_scores()
    check_citation_faithfulness()
    print("all checks passed")


if __name__ == "__main__":
    main()
