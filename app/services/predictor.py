import joblib
import pandas as pd

from pathlib import Path


class ModelPredictor:

    FEATURE_NAMES = [
        "age",
        "income",
        "credit_score",
        "existing_loans",
        "employment_years",
    ]

    def __init__(self):

        # ==========================================
        # Model Directory
        # ==========================================

        base_dir = (
            Path(__file__)
            .resolve()
            .parent
            .parent
        )

        self.models_dir = (
            base_dir / "models"
        )

        self.champion_path = (
            self.models_dir
            / "champion_model.pkl"
        )

        self.challenger_path = (
            self.models_dir
            / "challenger_model.pkl"
        )

        # ==========================================
        # Load Models
        # ==========================================

        self.load_models()


    # ==========================================
    # Load / Reload Models
    # ==========================================

    def load_models(self):

        self.champion = joblib.load(
            self.champion_path
        )

        self.challenger = joblib.load(
            self.challenger_path
        )

        print(
            "Champion model loaded."
        )

        print(
            "Challenger model loaded."
        )


    # ==========================================
    # Reload Models
    # ==========================================

    def reload_models(self):

        print(
            "Reloading models..."
        )

        self.load_models()

        print(
            "Models reloaded successfully."
        )


    # ==========================================
    # Prediction
    # ==========================================

    def predict(
        self,
        model_name,
        features
    ):

        # --------------------------------------
        # Select Model
        # --------------------------------------

        if model_name == "champion":

            model = self.champion

        elif model_name == "challenger":

            model = self.challenger

        else:

            raise ValueError(
                f"Unknown model: {model_name}"
            )


        # --------------------------------------
        # Create DataFrame
        # --------------------------------------

        X = pd.DataFrame(

            [features],

            columns=self.FEATURE_NAMES

        )


        # --------------------------------------
        # Prediction
        # --------------------------------------

        prediction = (
            model.predict(X)[0]
        )


        # --------------------------------------
        # Probability
        # --------------------------------------

        probability = (
            model.predict_proba(X)[0][1]
        )


        # --------------------------------------
        # Return Result
        # --------------------------------------

        return {

            "prediction": int(
                prediction
            ),

            "probability": float(
                probability
            ),

            "model_used": model_name,

        }