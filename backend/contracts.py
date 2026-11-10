"""Validated public inference response contracts."""
from typing import Literal
from pydantic import BaseModel, Field

class Provenance(BaseModel):
    model: str
    model_version: str
    threshold: float = Field(ge=0,le=1)
    positive_class: Literal[1]
    output_units: Literal["probability"]
    horizon: str
    dataset_sha256: str

class PredictionResponse(Provenance):
    probability: float = Field(ge=0,le=1)
    classification: str
    warnings: list[str]
    inputs: dict[str,int]

class Contribution(BaseModel):
    feature: str
    label: str
    value: float

class ShapResponse(Provenance):
    method: Literal["SHAP"]
    units: Literal["probability"]
    reference: float
    probability: float = Field(ge=0,le=1)
    reconstruction_error: float
    tolerance: float
    background: str
    configuration: str
    runtime_s: float
    contributions: list[Contribution]

class LimeResponse(Provenance):
    method: Literal["LIME"]
    units: str
    weights: list[float]
    conditions: list[tuple[str,float]]
    model_probability: float = Field(ge=0,le=1)
    # A linear local surrogate can extrapolate beyond [0,1]; do not clip its diagnostic output.
    surrogate_probability: float
    abs_difference: float
    local_r2: float
    intercept: float
    seed: int
    num_samples: int
    kernel_width: float
    discretizer: str
    runtime_s: float
