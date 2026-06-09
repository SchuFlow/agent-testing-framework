from collections import Counter
from typing import Dict, List, Any, Tuple


def _hashable_call(call: Dict[str, Any]) -> Tuple:
    return (
        call.get("tool_name"),
        tuple(sorted(call.get("args", {}).items()))
    )


def _is_getter(call: Dict[str, Any]) -> bool:
    name = call.get("tool_name", "")
    return name.startswith("Get_") or name.startswith("List_")


def compute_metrics(predicted, ground_truth, timeout_limit):
    gt_map = {x["id"]: x["expected_tool_calls"] for x in ground_truth}

    tp = fp = fn = 0
    total_latency = 0
    timeouts = 0
    successes = 0

    for pred in predicted:
        if pred["elapsed_time"] > timeout_limit:
            timeouts += 1
            continue

        successes += 1
        total_latency += pred["elapsed_time"]

        expected = gt_map.get(pred["id"], [])
        predicted_calls = pred.get("toolcalls", [])

        filtered_pred = [
            c for c in predicted_calls
            if not _is_getter(c) or c in expected
        ]

        expected_counts = Counter(map(_hashable_call, expected))
        pred_counts = Counter(map(_hashable_call, filtered_pred))

        for k in expected_counts:
            tp += min(expected_counts[k], pred_counts.get(k, 0))
            fn += max(0, expected_counts[k] - pred_counts.get(k, 0))

        for k in pred_counts:
            fp += max(0, pred_counts[k] - expected_counts.get(k, 0))

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = (2 * precision * recall) / (precision + recall) if precision + recall else 0

    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "avg_latency": total_latency / successes if successes else 0,
        "timeout_rate": timeouts / len(predicted) if predicted else 0,
    }
