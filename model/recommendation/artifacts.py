"""Verified loading for the recommendation model artifact bundle."""

import hashlib
import hmac
import io
import json
import os
import re
from dataclasses import dataclass
from numbers import Integral
from pathlib import Path
from typing import Any, Dict, List

import joblib

MODEL_ARTIFACT_FILES = (
    "rf_tech_stack_model.joblib",
    "preprocessor.joblib",
    "model_metadata.json",
)
MODEL_ARTIFACT_CHECKSUM_ENV = {
    MODEL_ARTIFACT_FILES[0]: "MODEL_ARTIFACT_SHA256",
    MODEL_ARTIFACT_FILES[1]: "PREPROCESSOR_ARTIFACT_SHA256",
    MODEL_ARTIFACT_FILES[2]: "MODEL_METADATA_SHA256",
}
EXPECTED_FEATURE_COUNT = 48


@dataclass(frozen=True)
class ModelArtifactBundle:
    model: Any
    preprocessor: Any
    classes: List[str]
    feature_names: List[str]
    metadata: Dict[str, Any]


def _read_verified_bytes(path: Path, expected_sha256: str) -> bytes:
    if not path.is_file():
        raise FileNotFoundError(f"Required model artifact is missing: {path.name}.")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", expected_sha256):
        raise ValueError(f"Trusted SHA-256 checksum is missing or invalid for {path.name}.")

    content = path.read_bytes()
    actual_sha256 = hashlib.sha256(content).hexdigest()
    if not hmac.compare_digest(actual_sha256, expected_sha256.lower()):
        raise ValueError(f"SHA-256 checksum mismatch for {path.name}.")
    return content


def _string_list(value: Any, label: str) -> List[str]:
    if not isinstance(value, (list, tuple)) or not value:
        raise ValueError(f"Model artifact {label} must be a non-empty list.")
    if any(not isinstance(item, str) or not item for item in value):
        raise ValueError(f"Model artifact {label} must contain non-empty strings.")
    return list(value)


def load_model_artifacts(model_dir: Path) -> ModelArtifactBundle:
    """Load a checksum-approved bundle and verify its feature/class compatibility."""
    paths = {name: Path(model_dir) / name for name in MODEL_ARTIFACT_FILES}
    checksums = {
        name: os.getenv(environment_key, "")
        for name, environment_key in MODEL_ARTIFACT_CHECKSUM_ENV.items()
    }
    verified_bytes = {
        name: _read_verified_bytes(paths[name], checksums[name])
        for name in MODEL_ARTIFACT_FILES
    }

    model_artifacts = joblib.load(io.BytesIO(verified_bytes[MODEL_ARTIFACT_FILES[0]]))
    preprocessor = joblib.load(io.BytesIO(verified_bytes[MODEL_ARTIFACT_FILES[1]]))
    metadata_bytes = verified_bytes[MODEL_ARTIFACT_FILES[2]]
    metadata = json.loads(metadata_bytes.decode("utf-8"))

    if not isinstance(model_artifacts, dict):
        raise ValueError("Model artifact must contain a model bundle.")
    model = model_artifacts.get("model")
    if model is None or not callable(getattr(model, "predict_proba", None)):
        raise ValueError("Model artifact bundle is missing a probability classifier.")

    classes = _string_list(model_artifacts.get("classes"), "classes")
    feature_names = _string_list(model_artifacts.get("feature_names"), "feature_names")
    if not isinstance(metadata, dict):
        raise ValueError("Model metadata must be a JSON object.")
    if not isinstance(metadata.get("model_version"), str) or not metadata["model_version"].strip():
        raise ValueError("Model metadata is missing model_version.")

    metadata_features = metadata.get("num_features")
    if (
        isinstance(metadata_features, bool)
        or not isinstance(metadata_features, int)
        or metadata_features != EXPECTED_FEATURE_COUNT
        or len(feature_names) != EXPECTED_FEATURE_COUNT
    ):
        raise ValueError("Model metadata and artifact must define exactly 48 features.")

    metadata_classes = _string_list(metadata.get("target_classes"), "target_classes")
    if metadata_classes != classes:
        raise ValueError("Model classes do not match model metadata.")

    get_feature_names = getattr(preprocessor, "get_feature_names", None)
    transform_single = getattr(preprocessor, "transform_single", None)
    if (
        not callable(get_feature_names)
        or not callable(transform_single)
        or list(get_feature_names()) != feature_names
    ):
        raise ValueError("Model feature ordering does not match the preprocessor.")

    model_feature_count = getattr(model, "n_features_in_", EXPECTED_FEATURE_COUNT)
    if model_feature_count != EXPECTED_FEATURE_COUNT:
        raise ValueError("Classifier feature count does not match model metadata.")
    model_classes = getattr(model, "classes_", None)
    if model_classes is not None:
        classifier_classes = list(model_classes)
        named_classes_match = [str(label) for label in classifier_classes] == classes
        encoded_classes_match = (
            all(
                isinstance(label, Integral) and not isinstance(label, bool)
                for label in classifier_classes
            )
            and [int(label) for label in classifier_classes] == list(range(len(classes)))
        )
        if not named_classes_match and not encoded_classes_match:
            raise ValueError("Classifier classes do not match the model artifact bundle.")

    return ModelArtifactBundle(
        model=model,
        preprocessor=preprocessor,
        classes=classes,
        feature_names=feature_names,
        metadata=metadata,
    )
