"""Leakage checks and metrics for lawyer-reviewed ClauseMap retrieval evaluations."""

import json
from pathlib import Path


class EvaluationError(ValueError):
    pass


def load_json_files(directory: Path):
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(directory.glob("*.json"))]


def validate_case_splits(cases):
    errors = []
    cluster_splits = {}
    for case in cases:
        case_id = case.get("case_id", "unknown")
        split = case.get("split")
        cluster = case.get("query_provenance_cluster_id")
        if split not in {"development", "final_test"}:
            errors.append(f"{case_id}: split must be development or final_test")
        if not cluster or cluster == "unknown":
            errors.append(f"{case_id}: query provenance cluster must be assigned before evaluation")
        elif cluster in cluster_splits and cluster_splits[cluster] != split:
            errors.append(f"{case_id}: provenance cluster {cluster} appears in both splits")
        else:
            cluster_splits[cluster] = split
        if split == "final_test":
            exclusions = {item.get("document_id"): item.get("reason") for item in case.get("excluded_documents", [])}
            if exclusions.get(case.get("query_document_id")) != "query_document":
                errors.append(f"{case_id}: final test must exclude the query document")
            if not any(reason == "same_provenance_cluster" for reason in exclusions.values()):
                errors.append(f"{case_id}: final test must record same-cluster exclusions")
    return errors


def calculate_metrics(labels):
    validated = [item for item in labels if item.get("legal_review_status") == "lawyer_validated"]
    if not validated:
        return {
            "status": "no_lawyer_validated_labels",
            "validated_queries": 0,
            "metrics": None,
            "warning": "No performance result may be reported until lawyer-validated labels exist.",
        }
    useful = []
    baseline_useful = []
    citation_checks = []
    category_checks = []
    orientation_checks = []
    unsupported = 0
    abstention_checks = []
    schema_checks = []
    elapsed = []
    for label in validated:
        assessments = label.get("result_assessments", [])
        useful.append(any(item.get("lawyer_useful") is True and item.get("rank", 999) <= 3 for item in assessments))
        baseline = label.get("keyword_baseline_assessments", [])
        baseline_useful.append(any(item.get("lawyer_useful") is True and item.get("rank", 999) <= 3 for item in baseline))
        citation_checks.extend(item["citation_exact"] for item in assessments if isinstance(item.get("citation_exact"), bool))
        category_checks.extend(item["category_correct"] for item in assessments if isinstance(item.get("category_correct"), bool))
        orientation_checks.extend(
            orientation["correct"]
            for item in assessments
            for orientation in item.get("orientation_assessments", [])
            if isinstance(orientation.get("correct"), bool)
        )
        unsupported += sum(1 for item in assessments if item.get("unsupported_citation") is True)
        abstention_checks.append(label.get("expected_abstention") == label.get("actual_abstention"))
        if isinstance(label.get("output_schema_valid"), bool):
            schema_checks.append(label["output_schema_valid"])
        if isinstance(label.get("seconds_to_first_useful_precedent"), (int, float)):
            elapsed.append(label["seconds_to_first_useful_precedent"])

    ratio = lambda values: sum(values) / len(values) if values else None
    return {
        "status": "lawyer_validated_results_available",
        "validated_queries": len(validated),
        "metrics": {
            "top3_lawyer_useful_rate": ratio(useful),
            "keyword_baseline_top3_lawyer_useful_rate": ratio(baseline_useful),
            "exact_citation_accuracy": ratio(citation_checks),
            "category_classification_accuracy": ratio(category_checks),
            "issue_orientation_accuracy": ratio(orientation_checks),
            "unsupported_citation_count": unsupported,
            "appropriate_abstention_accuracy": ratio(abstention_checks),
            "output_schema_consistency": ratio(schema_checks),
            "mean_seconds_to_first_useful_precedent": (sum(elapsed) / len(elapsed) if elapsed else None),
        },
        "warning": "Metrics describe only the inspectable lawyer-validated sample and must not be generalized to the market.",
    }


def evaluate_directories(cases_dir: Path, labels_dir: Path):
    cases = load_json_files(cases_dir)
    errors = validate_case_splits(cases)
    if errors:
        raise EvaluationError("; ".join(errors))
    labels = load_json_files(labels_dir)
    known_cases = {case["case_id"] for case in cases}
    unknown = sorted(label.get("case_id") for label in labels if label.get("case_id") not in known_cases)
    if unknown:
        raise EvaluationError(f"Labels reference unknown cases: {unknown}")
    result = calculate_metrics(labels)
    result["case_count"] = len(cases)
    return result
