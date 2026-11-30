#!/usr/bin/env python3
"""Phase 746B: exact finite-population upper bounds for zero-event strata.

For a stratified SRS without replacement, if zero sampled units are positive,
the probability of observing zero positives under a population allocation
K_h is prod_h C(N_h-K_h, n_h) / C(N_h, n_h).

For fixed total K=sum(K_h), this module maximizes that probability over every
feasible allocation. The negative-log probability is separable and has
nondecreasing marginal increments within each stratum, so a min-heap that
repeatedly takes the smallest next increment gives the global maximum.
The one-sided (1-alpha) upper confidence limit is the largest K for which
this worst-case zero-observation probability remains at least alpha.

This is a post-preregistration sensitivity audit. It does not replace or
rewrite the Phase 746 preregistered normal-approximation estimator.
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
from pathlib import Path
from typing import Any

EXACT_STATUS = "MATCH_BULK_AND_PRIMARY_XML"
ZERO_EVENT_ROLES = (
    "CONTROL_BUY_WITHOUT_VENUE",
    "CONTROL_PRIVATE_PURCHASE",
)


def _next_increment(population_n: int, sample_n: int, positives: int) -> float | None:
    """Negative-log probability increment for adding one population positive."""
    remaining_population = population_n - positives
    numerator = remaining_population - sample_n
    if numerator <= 0:
        return None
    return -math.log(numerator / remaining_population)


def max_zero_probability_allocation(
    population_counts: list[int],
    sample_counts: list[int],
    total_positives: int,
) -> tuple[float, list[int]]:
    """Return log(max P[zero observed]) and a maximizing stratum allocation."""
    if len(population_counts) != len(sample_counts) or not population_counts:
        raise ValueError("strata_shape_mismatch")
    if any(n < 0 or N < 0 or n > N for N, n in zip(population_counts, sample_counts)):
        raise ValueError("invalid_stratum_counts")
    capacity = sum(N - n for N, n in zip(population_counts, sample_counts))
    if total_positives < 0 or total_positives > capacity:
        raise ValueError("total_positives_outside_zero_observation_support")

    allocation = [0] * len(population_counts)
    heap: list[tuple[float, int]] = []
    for index, (N, n) in enumerate(zip(population_counts, sample_counts)):
        increment = _next_increment(N, n, 0)
        if increment is not None:
            heapq.heappush(heap, (increment, index))

    log_probability = 0.0
    for _ in range(total_positives):
        if not heap:
            return float("-inf"), allocation
        increment, index = heapq.heappop(heap)
        allocation[index] += 1
        log_probability -= increment
        next_increment = _next_increment(
            population_counts[index], sample_counts[index], allocation[index]
        )
        if next_increment is not None:
            heapq.heappush(heap, (next_increment, index))

    return log_probability, allocation


def exact_zero_event_upper_bound(
    population_counts: list[int],
    sample_counts: list[int],
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Exact one-sided upper confidence limit for total positives after zero hits."""
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha_must_be_between_zero_and_one")
    capacity = sum(N - n for N, n in zip(population_counts, sample_counts))
    threshold = math.log(alpha)

    # Find the first total K for which even the most difficult allocation
    # makes observing zero positives a < alpha event.
    logp = 0.0
    allocation = [0] * len(population_counts)
    heap: list[tuple[float, int]] = []
    for index, (N, n) in enumerate(zip(population_counts, sample_counts)):
        increment = _next_increment(N, n, 0)
        if increment is not None:
            heapq.heappush(heap, (increment, index))

    first_rejected = None
    first_rejected_logp = None
    first_rejected_allocation = None
    total = 0
    while total < capacity and heap:
        increment, index = heapq.heappop(heap)
        allocation[index] += 1
        total += 1
        logp -= increment
        next_increment = _next_increment(
            population_counts[index], sample_counts[index], allocation[index]
        )
        if next_increment is not None:
            heapq.heappush(heap, (next_increment, index))
        if logp < threshold:
            first_rejected = total
            first_rejected_logp = logp
            first_rejected_allocation = allocation.copy()
            break

    if first_rejected is None:
        upper_count = capacity
        upper_logp, upper_allocation = max_zero_probability_allocation(
            population_counts, sample_counts, upper_count
        )
        rejected_logp = None
        rejected_allocation = None
    else:
        upper_count = first_rejected - 1
        upper_logp, upper_allocation = max_zero_probability_allocation(
            population_counts, sample_counts, upper_count
        )
        rejected_logp = first_rejected_logp
        rejected_allocation = first_rejected_allocation

    total_population = sum(population_counts)
    return {
        "method": "exact_stratified_hypergeometric_worst_case_allocation",
        "confidence_level": 1.0 - alpha,
        "one_sided": True,
        "observed_sample_positives": 0,
        "upper_population_positive_count": upper_count,
        "population_total": total_population,
        "upper_population_positive_rate": upper_count / total_population,
        "max_zero_observation_probability_at_upper_count": math.exp(upper_logp),
        "maximizing_allocation_at_upper_count": upper_allocation,
        "first_rejected_population_positive_count": first_rejected,
        "max_zero_observation_probability_at_first_rejected_count": (
            math.exp(rejected_logp) if rejected_logp is not None else None
        ),
        "maximizing_allocation_at_first_rejected_count": rejected_allocation,
        "strata": [
            {"population_count": N, "sample_count": n}
            for N, n in zip(population_counts, sample_counts)
        ],
    }


def audit_manifest(manifest: dict[str, Any], alpha: float = 0.05) -> dict[str, Any]:
    if manifest.get("phase") != 746:
        raise ValueError("unexpected_manifest_phase")
    if manifest.get("status") != "PASS_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION":
        raise ValueError("phase746_manifest_not_accepted")
    design = manifest["sample_design"]["role_plans"]
    results = manifest["primary_results"]
    output = {}
    for role in ZERO_EVENT_ROLES:
        plan = design[role]
        role_rows = [row for row in results if row.get("sample_role") == role]
        if len(role_rows) != int(plan["sample_total"]):
            raise ValueError(f"sample_count_mismatch:{role}")
        if any(row.get("primary_status") != EXACT_STATUS for row in role_rows):
            raise ValueError(f"nonresponse_present:{role}")
        if any(int(row.get("same_sentence_positive_row_count", 0)) > 0 for row in role_rows):
            raise ValueError(f"observed_positive_present:{role}")
        strata = list(plan["strata"].values())
        bound = exact_zero_event_upper_bound(
            [int(x["population_count"]) for x in strata],
            [int(x["sample_count"]) for x in strata],
            alpha=alpha,
        )
        bound["role"] = role
        bound["sample_total"] = int(plan["sample_total"])
        output[role] = bound
    return {
        "phase": "746B",
        "source_phase": 746,
        "source_manifest_generated_utc": manifest["generated_utc"],
        "source_manifest_status": manifest["status"],
        "interpretation": (
            "Post-preregistration exact one-sided finite-population sensitivity "
            "bounds for the two zero-observed-positive control samples. "
            "These do not replace the preregistered estimator or establish "
            "that the population prevalence is zero."
        ),
        "zero_event_bounds": output,
        "preregistered_degenerate_normal_intervals_flagged": True,
        "strategy_or_signal_implication": "NONE",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    result = audit_manifest(manifest)
    result["source_manifest_sha256"] = hashlib.sha256(args.manifest.read_bytes()).hexdigest()
    result["source_artifact_id"] = 15407438094
    result["source_artifact_zip_sha256"] = "4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
