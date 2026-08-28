from datetime import datetime

from pydantic import BaseModel, Field


# ==========================================
# Prediction Request
# ==========================================

class PredictRequest(BaseModel):

    age: int = Field(
        ...,
        ge=18,
        le=100,
        description="Applicant age"
    )

    income: float = Field(
        ...,
        gt=0,
        description="Annual income"
    )

    credit_score: int = Field(
        ...,
        ge=300,
        le=850,
        description="Credit score"
    )

    existing_loans: int = Field(
        ...,
        ge=0,
        description="Number of existing loans"
    )

    employment_years: float = Field(
        ...,
        ge=0,
        description="Years of employment"
    )


# ==========================================
# Prediction Response
# ==========================================

class PredictResponse(BaseModel):

    request_id: str

    prediction: str

    probability: float

    model_used: str

    timestamp: datetime


# ==========================================
# Feedback Request
# ==========================================

class FeedbackRequest(BaseModel):

    request_id: str = Field(
        ...,
        description="Unique ID returned by /predict"
    )

    actual_outcome: str = Field(
        ...,
        description="Actual outcome: approved or rejected"
    )