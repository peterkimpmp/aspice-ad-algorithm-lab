"""Reference scoring occurs after inference; failed runs stay in denominators."""

import json
import math

from adlab.triage.prediction import CAUSE_TYPES, FAILURE_TYPES, validate_prediction


def interval_iou(a, b):
    if a == b and a[0] == a[1]:
        return 1.0
    intersection = max(0, min(a[1], b[1]) - max(a[0], b[0]))
    union = max(a[1], b[1]) - min(a[0], b[0])
    return intersection / union if union > 0 else 0.0


def classification(pairs, categories):
    columns = [*categories, "invalid_or_abstention"]
    matrix = [[0] * len(columns) for _ in categories]
    for actual, predicted in pairs:
        matrix[categories.index(actual)][columns.index(predicted if predicted in categories else columns[-1])] += 1
    per_class = {}
    for i, label in enumerate(categories):
        tp = matrix[i][i]
        support = sum(matrix[i])
        fp = sum(row[i] for row in matrix) - tp
        fn = support - tp
        denominator = 2 * tp + fp + fn
        per_class[label] = {"support": support, "f1": 2 * tp / denominator if denominator else 0.0}
    supported = [v["f1"] for v in per_class.values() if v["support"]]
    return {
        "row_labels": list(categories), "column_labels": columns, "confusion_matrix": matrix,
        "per_class": per_class,
        "macro_f1": sum(v["f1"] for v in per_class.values()) / len(categories) if pairs else None,
        "supported_class_macro_f1": sum(supported) / len(supported) if supported else None,
        "valid_references": len(pairs),
    }


def evaluate(references, runs, durations):
    expected = [r["episode_id"] for r in references]
    if len(expected) != len(set(expected)):
        raise ValueError("Duplicate reference IDs")
    by_id = {}
    for run in runs:
        eid = run["episode_id"]
        if eid in by_id or eid not in expected:
            raise ValueError("Duplicate or unexpected run ID")
        by_id[eid] = run
    pairs = {"failure_type": [], "likely_cause": []}
    excluded = {"failure_type": [], "likely_cause": [], "evidence": []}
    hits, evidence_n, invalid, details = 0, 0, [], []
    for ref in references:
        eid = ref["episode_id"]
        run = by_id.get(eid, {})
        prediction = None
        if run.get("status") == "ok":
            try:
                prediction = validate_prediction(json.dumps(run.get("prediction")), durations[eid])
            except (ValueError, TypeError, OverflowError):
                pass
        if prediction is None:
            invalid.append(eid)
        for field, key, categories in [("failure_type", "focal_failure_type", FAILURE_TYPES),
                                       ("likely_cause", "primary_factor", CAUSE_TYPES)]:
            value = ref.get(key)
            if value is None:
                excluded[field].append(eid)
            elif value not in categories:
                raise ValueError(f"Unknown reference category: {value}")
            else:
                pairs[field].append((value, prediction[field] if prediction else None))
        window = [ref.get("evidence_start_s"), ref.get("evidence_end_s")]
        iou = None
        if any(v is None for v in window):
            excluded["evidence"].append(eid)
        else:
            if not all(type(v) in (float, int) and math.isfinite(v) for v in window):
                raise ValueError("Non-numeric reference window")
            if not 0 <= window[0] <= window[1] <= durations[eid]:
                raise ValueError("Invalid reference window bounds")
            evidence_n += 1
            iou = interval_iou(window, prediction["evidence"]) if prediction else 0.0
            hits += iou >= 0.5
        details.append({"episode_id": eid, "reference_failure": ref.get("focal_failure_type"),
                        "reference_cause": ref.get("primary_factor"), "prediction": prediction,
                        "evidence_iou": iou, "run_status": run.get("status", "missing")})
    accounting = {}
    for key in ("latency_s", "cost_usd", "input_tokens", "output_tokens"):
        values = [by_id.get(eid, {}).get(key) for eid in expected]
        known = [v for v in values if type(v) in (int, float) and math.isfinite(v) and v >= 0]
        accounting[key] = {"known_runs": len(known), "unknown_runs": len(values) - len(known),
                           "total": sum(known) if len(known) == len(values) else None,
                           "mean_known": sum(known) / len(known) if known else None}
    return {"runs_expected": len(expected), "invalid_or_missing_ids": invalid,
            "failure_type": classification(pairs["failure_type"], FAILURE_TYPES),
            "likely_cause": classification(pairs["likely_cause"], CAUSE_TYPES),
            "evidence": {"threshold_iou": 0.5, "hits": hits, "denominator": evidence_n,
                         "hit_rate": hits / evidence_n if evidence_n else None},
            "excluded_reference_ids": excluded, "accounting": accounting, "details": details}
