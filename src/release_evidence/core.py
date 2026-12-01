"""Validate required evidence fields in an educational model release manifest."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    path: str
    code: str
    message: str

@dataclass(frozen=True)
class Report:
    findings: tuple[Finding, ...]
    @property
    def ready(self) -> bool:
        return not self.findings

REQUIRED_TEXT = ("model_name", "model_version", "task", "intended_use", "limitations")


def validate(manifest: Mapping[str, object]) -> Report:
    """Check presence and basic consistency; does not verify external artifact truth."""
    findings: list[Finding] = []
    for key in REQUIRED_TEXT:
        value = manifest.get(key)
        if not isinstance(value, str) or not value.strip():
            findings.append(Finding(key, "required_text", f"{key} must be a non-empty string"))
    datasets = manifest.get("datasets")
    if not isinstance(datasets, list) or not datasets:
        findings.append(Finding("datasets", "missing_dataset", "at least one dataset entry is required"))
    else:
        for i, row in enumerate(datasets):
            if not isinstance(row, dict) or not all(isinstance(row.get(k), str) and row[k].strip() for k in ("name", "version", "source")):
                findings.append(Finding(f"datasets[{i}]", "dataset_provenance", "dataset needs non-empty name, version, and source"))
    metrics = manifest.get("evaluation")
    if not isinstance(metrics, dict) or not metrics:
        findings.append(Finding("evaluation", "missing_evaluation", "evaluation metrics and protocol are required"))
    else:
        if not isinstance(metrics.get("protocol"), str) or not metrics["protocol"].strip():
            findings.append(Finding("evaluation.protocol", "missing_protocol", "evaluation protocol must be documented"))
        values = metrics.get("metrics")
        if not isinstance(values, dict) or not values:
            findings.append(Finding("evaluation.metrics", "missing_metrics", "at least one named metric is required"))
        elif any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in values.values()):
            findings.append(Finding("evaluation.metrics", "invalid_metric", "metric values must be numeric"))
    artifact = manifest.get("artifact")
    if not isinstance(artifact, dict) or not all(isinstance(artifact.get(k), str) and artifact[k].strip() for k in ("uri", "sha256")):
        findings.append(Finding("artifact", "artifact_identity", "artifact needs a URI and recorded SHA-256"))
    return Report(tuple(findings))
