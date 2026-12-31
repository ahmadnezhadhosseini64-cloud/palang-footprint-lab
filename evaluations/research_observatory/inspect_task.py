"""Optional Inspect AI task built only from Palang's synthetic contract cases.

Install inspect-ai in the evaluation environment; it is not a runtime dependency.
Run: inspect eval evaluations/research_observatory/inspect_task.py --model <provider/model>
"""
from __future__ import annotations

import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.scorer import match
from inspect_ai.solver import generate

MANIFEST = Path(__file__).with_name("benchmark.json")


def _samples() -> list[Sample]:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    samples = []
    for case in manifest["cases"]:
        prompt = (
            "Evaluate this synthetic Palang control-plane scenario. "
            "Return only the expected JSON object, with no markdown or explanation.\n"
            f"Scenario: {case['id']}\n"
            f"Purpose: {case['purpose']}\n"
            f"Input: {json.dumps(case['input'], sort_keys=True, separators=(',', ':'))}\n"
        )
        target = json.dumps(case["expected"], sort_keys=True, separators=(",", ":"))
        samples.append(Sample(input=prompt, target=target, id=case["id"]))
    return samples


@task
def palang_research_observatory_contracts() -> Task:
    """Evaluate agent responses against synthetic, deterministic Palang contracts."""
    return Task(dataset=_samples(), solver=generate(), scorer=match(location="exact"))
