#!/usr/bin/env python3
"""Compare ClauseMap predictions with human-validated labels."""

import argparse
import json
import re
from pathlib import Path


def normalized_section(value):
    return re.sub(r"[^a-z0-9]+", " ", value.casefold()).strip() if value else ""


def section_matches(expected, predicted):
    left, right = normalized_section(expected), normalized_section(predicted)
    return bool(left and right and (left == right or left in right or right in left))


def load_by_case(directory: Path):
    result = {}
    for path in sorted(directory.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        result[payload["case_id"]] = payload
    return result


def score(labels, predictions):
    tp = fp = fn = tn = 0
    citation_correct = citation_total = 0
    per_category = {}
    for case_id, label in labels.items():
        prediction = predictions.get(case_id)
        if not prediction:
            continue
        for category, truth in label["categories"].items():
            if truth["present"] is None:
                continue
            guess = prediction.get("categories", {}).get(category, {}).get("present")
            bucket = per_category.setdefault(category, {"tp": 0, "fp": 0, "fn": 0, "tn": 0})
            if truth["present"] is True and guess is True:
                tp += 1
                bucket["tp"] += 1
                citation_total += 1
                predicted_section = prediction["categories"][category].get("section")
                citation_correct += int(section_matches(truth.get("section"), predicted_section))
            elif truth["present"] is False and guess is True:
                fp += 1
                bucket["fp"] += 1
            elif truth["present"] is True:
                fn += 1
                bucket["fn"] += 1
            else:
                tn += 1
                bucket["tn"] += 1
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * precision * recall / (precision + recall) if precision is not None and recall is not None and precision + recall else None
    return {
        "cases_scored": len(set(labels) & set(predictions)),
        "micro": {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": precision, "recall": recall, "f1": f1},
        "citation_section_accuracy": citation_correct / citation_total if citation_total else None,
        "citation_section_total": citation_total,
        "per_category_counts": per_category,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("labels", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--include-drafts", action="store_true", help="development only; never report as a benchmark")
    args = parser.parse_args(argv)
    labels = load_by_case(args.labels)
    if not args.include_drafts:
        labels = {key: value for key, value in labels.items() if value.get("label_status") == "human_validated"}
    if not labels:
        print("No human-validated labels found; benchmark not calculated.")
        return 2
    predictions = load_by_case(args.predictions)
    print(json.dumps(score(labels, predictions), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
