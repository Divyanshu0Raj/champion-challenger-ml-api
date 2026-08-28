from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException

from app.core.router import TrafficRouter

from app.core.schema import (
    PredictRequest,
    PredictResponse,
    FeedbackRequest,
)

from app.services.predictor import ModelPredictor
from app.services.logger import PredictionLogger
from app.services.evaluator import ModelEvaluator
from app.services.model_manager import ModelManager
from app.core.config import EXPERIMENT_ID


# ==========================================
# FastAPI Application
# ==========================================

app = FastAPI(
    title="Champion-Challenger ML API",
    description="90/10 A/B testing system for ML models",
    version="1.0.0",
)


# ==========================================
# Initialize ML Services
# ==========================================
model_manager = ModelManager()

predictor = ModelPredictor()

prediction_logger = PredictionLogger()

traffic_router = TrafficRouter()

model_evaluator = ModelEvaluator()


# ==========================================
# Root Endpoint
# ==========================================

@app.get("/")
def root():

    return {
        "message": "Champion-Challenger ML API is running"
    }


# ==========================================
# Health Check
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


# ==========================================
# Experiment Configuration
# ==========================================

@app.get("/experiment")
def experiment():

    challenger_percentage = (
        traffic_router.challenger_percentage
    )

    champion_percentage = (
        1 - challenger_percentage
    )

    return {

        "experiment": "90/10 Champion-Challenger",

        "challenger_traffic_percentage": (
            challenger_percentage
        ),

        "champion_traffic_percentage": (
            champion_percentage
        ),
    }


# ==========================================
# Prediction Endpoint
# ==========================================

@app.post(
    "/predict",
    response_model=PredictResponse
)
def predict(request: PredictRequest):

    # --------------------------------------
    # 1. Choose Champion or Challenger
    # --------------------------------------

    model_name = (
        traffic_router.choose_model()
    )


    # --------------------------------------
    # 2. Prepare features
    # --------------------------------------

    features = [

        request.age,

        request.income,

        request.credit_score,

        request.existing_loans,

        request.employment_years,

    ]


    # --------------------------------------
    # Features for MySQL logging
    # --------------------------------------

    input_features = {

        "age": request.age,

        "income": request.income,

        "credit_score": request.credit_score,

        "existing_loans": request.existing_loans,

        "employment_years": request.employment_years,

    }


    # --------------------------------------
    # 3. Generate request ID
    # --------------------------------------

    request_id = str(uuid4())


    # --------------------------------------
    # 4. Generate timestamp
    # --------------------------------------

    timestamp = datetime.now(timezone.utc)


    # --------------------------------------
    # 5. Run selected model
    # --------------------------------------

    try:

        result = predictor.predict(

            model_name=model_name,

            features=features,

        )

    except ValueError as error:

        raise HTTPException(

            status_code=400,

            detail=str(error),

        )


    # --------------------------------------
    # 6. Convert prediction
    # --------------------------------------

    prediction = (

        "approved"

        if result["prediction"] == 1

        else "rejected"

    )


    # --------------------------------------
    # 7. Save prediction to MySQL
    # --------------------------------------

    try:

        prediction_logger.log_prediction(

        request_id=request_id,

        experiment_id=EXPERIMENT_ID,

        timestamp=timestamp.strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        model_used=model_name,

        input_features=input_features,

        prediction=prediction,

        probability=result["probability"],
    )
    except RuntimeError as error:

        raise HTTPException(

            status_code=500,

            detail=str(error),

        )


    # --------------------------------------
    # 8. Return prediction
    # --------------------------------------

    return PredictResponse(

        request_id=request_id,

        prediction=prediction,

        probability=result["probability"],

        model_used=model_name,

        timestamp=timestamp,

    )


# ==========================================
# Feedback Endpoint
# ==========================================

@app.post("/feedback")
def feedback(request: FeedbackRequest):

    # --------------------------------------
    # 1. Normalize outcome
    # --------------------------------------

    actual_outcome = (

        request.actual_outcome
        .strip()
        .lower()

    )


    # --------------------------------------
    # 2. Validate outcome
    # --------------------------------------

    if actual_outcome not in {

        "approved",

        "rejected",

    }:

        raise HTTPException(

            status_code=400,

            detail=(
                "actual_outcome must be "
                "'approved' or 'rejected'"
            ),

        )


    # --------------------------------------
    # 3. Update MySQL
    # --------------------------------------

    try:

        rows_updated = (

            prediction_logger.update_outcome(

                request_id=request.request_id,

                actual_outcome=actual_outcome,

            )

        )

    except RuntimeError as error:

        raise HTTPException(

            status_code=500,

            detail=str(error),

        )


    # --------------------------------------
    # 4. Check request ID
    # --------------------------------------

    if rows_updated == 0:

        raise HTTPException(

            status_code=404,

            detail=(

                "No prediction found for "

                f"request_id: "
                f"{request.request_id}"

            ),

        )


    # --------------------------------------
    # 5. Return success
    # --------------------------------------

    return {

        "status": "updated",

        "request_id": request.request_id,

        "actual_outcome": actual_outcome,

    }


# ==========================================
# Model Metrics Endpoint
# ==========================================

@app.get("/metrics")
def metrics():

    try:

        results = (

            model_evaluator.compare_models()

        )

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=str(error),

        )

    return results

# ==========================================
# Promotion Check Endpoint
# ==========================================

@app.get("/promotion-check")
def promotion_check():

    try:

        metrics = (
            model_evaluator.compare_models()
        )

        champion_metrics = (
            metrics["champion"]
        )

        challenger_metrics = (
            metrics["challenger"]
        )

        decision = (
            model_manager.check_promotion(
                champion_metrics,
                challenger_metrics,
            )
        )

        return {

            "champion": champion_metrics,

            "challenger": challenger_metrics,

            "promotion": decision,

        }

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=str(error),

        )


# ==========================================
# Promote Challenger Endpoint
# ==========================================

@app.post("/promote")
def promote():

    try:

        metrics = (
            model_evaluator.compare_models()
        )

        champion_metrics = (
            metrics["champion"]
        )

        challenger_metrics = (
            metrics["challenger"]
        )


        # ----------------------------------
        # Check eligibility
        # ----------------------------------

        decision = (
            model_manager.check_promotion(
                champion_metrics,
                challenger_metrics,
            )
        )


        if not decision["eligible"]:

            raise HTTPException(

                status_code=400,

                detail={
                    "message": (
                        "Challenger is not "
                        "eligible for promotion."
                    ),

                    "reason": decision["reason"],

                },

            )


        # ----------------------------------
        # Promote
        # ----------------------------------

        result = (
            model_manager.promote_challenger()
        )


        return {

            "promotion": result,

            "metrics": {

                "champion": champion_metrics,

                "challenger": challenger_metrics,

            },

        }

    except HTTPException:

        raise

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=str(error),

        )
