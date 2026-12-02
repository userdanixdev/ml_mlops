
from pydantic import BaseModel, ConfigDict, Field


class PredictionInput(BaseModel):
    """Schema de entrada para as 30 características do modelo."""

    model_config = ConfigDict(extra="forbid")

    mean_radius: float = Field(gt=0)
    mean_texture: float = Field(gt=0)
    mean_perimeter: float = Field(gt=0)
    mean_area: float = Field(gt=0)
    mean_smoothness: float = Field(gt=0)
    mean_compactness: float = Field(gt=0)
    mean_concavity: float = Field(ge=0)
    mean_concave_points: float = Field(ge=0)
    mean_symmetry: float = Field(gt=0)
    mean_fractal_dimension: float = Field(gt=0)

    radius_error: float = Field(ge=0)
    texture_error: float = Field(ge=0)
    perimeter_error: float = Field(ge=0)
    area_error: float = Field(ge=0)
    smoothness_error: float = Field(ge=0)
    compactness_error: float = Field(ge=0)
    concavity_error: float = Field(ge=0)
    concave_points_error: float = Field(ge=0)
    symmetry_error: float = Field(ge=0)
    fractal_dimension_error: float = Field(ge=0)

    worst_radius: float = Field(gt=0)
    worst_texture: float = Field(gt=0)
    worst_perimeter: float = Field(gt=0)
    worst_area: float = Field(gt=0)
    worst_smoothness: float = Field(gt=0)
    worst_compactness: float = Field(gt=0)
    worst_concavity: float = Field(ge=0)
    worst_concave_points: float = Field(ge=0)
    worst_symmetry: float = Field(gt=0)
    worst_fractal_dimension: float = Field(gt=0)


class PredictionOutput(BaseModel):
    """Schema de resposta da API."""

    prediction: int
    predicted_class: str
    model_name: str
    model_version: str
