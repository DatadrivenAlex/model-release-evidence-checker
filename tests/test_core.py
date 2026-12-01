from release_evidence import validate


def valid_manifest():
    return {"model_name":"demo", "model_version":"1.0.0", "task":"classification",
            "intended_use":"teaching example", "limitations":"synthetic data only",
            "datasets":[{"name":"sample","version":"v1","source":"generated"}],
            "evaluation":{"protocol":"fixed holdout", "metrics":{"accuracy":0.8}},
            "artifact":{"uri":"models/demo.bin", "sha256":"abc123"}}

def test_complete_manifest_passes():
    assert validate(valid_manifest()).ready

def test_missing_evaluation_is_reported():
    data = valid_manifest(); del data["evaluation"]
    assert "missing_evaluation" in {f.code for f in validate(data).findings}

def test_provenance_requires_dataset_version_and_source():
    data = valid_manifest(); data["datasets"] = [{"name":"sample"}]
    assert "dataset_provenance" in {f.code for f in validate(data).findings}

def test_metric_values_must_be_numeric_not_boolean():
    data = valid_manifest(); data["evaluation"]["metrics"] = {"accuracy": True}
    assert "invalid_metric" in {f.code for f in validate(data).findings}

def test_artifact_hash_record_is_required():
    data = valid_manifest(); data["artifact"] = {"uri":"model.bin"}
    assert "artifact_identity" in {f.code for f in validate(data).findings}

def test_limitations_must_be_explicit():
    data = valid_manifest(); data["limitations"] = " "
    assert "required_text" in {f.code for f in validate(data).findings}
