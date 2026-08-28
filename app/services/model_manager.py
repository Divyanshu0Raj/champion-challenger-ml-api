import os
import shutil
from datetime import datetime

from app.core.config import (
    MIN_EVALUATION_SAMPLES,
    MIN_ACCURACY_IMPROVEMENT,
)


class ModelManager:

    def __init__(self):

        self.models_directory = (
            "app/models"
        )

        self.champion_path = os.path.join(
            self.models_directory,
            "champion_model.pkl",
        )

        self.challenger_path = os.path.join(
            self.models_directory,
            "challenger_model.pkl",
        )

        self.backup_directory = os.path.join(
            self.models_directory,
            "backups",
        )


    # ==========================================
    # Check Promotion Eligibility
    # ==========================================

    def check_promotion(
        self,
        champion_metrics,
        challenger_metrics,
    ):

        champion_samples = (
            champion_metrics["samples"]
        )

        challenger_samples = (
            challenger_metrics["samples"]
        )

        champion_accuracy = (
            champion_metrics["accuracy"]
        )

        challenger_accuracy = (
            challenger_metrics["accuracy"]
        )


        # --------------------------------------
        # Check sample size
        # --------------------------------------

        if (
            challenger_samples
            < MIN_EVALUATION_SAMPLES
        ):

            return {

                "eligible": False,

                "reason": (
                    "Not enough Challenger "
                    "evaluation samples."
                ),

            }


        # --------------------------------------
        # Check metric availability
        # --------------------------------------

        if (
            champion_accuracy is None
            or challenger_accuracy is None
        ):

            return {

                "eligible": False,

                "reason": (
                    "Model metrics are not "
                    "available."
                ),

            }


        # --------------------------------------
        # Calculate improvement
        # --------------------------------------

        improvement = (

            challenger_accuracy
            - champion_accuracy

        )


        # --------------------------------------
        # Check improvement
        # --------------------------------------

        if (
            improvement
            < MIN_ACCURACY_IMPROVEMENT
        ):

            return {

                "eligible": False,

                "reason": (
                    "Challenger improvement "
                    "is below required threshold."
                ),

                "accuracy_improvement": (
                    improvement
                ),

            }


        # --------------------------------------
        # Promotion allowed
        # --------------------------------------

        return {

            "eligible": True,

            "reason": (
                "Challenger meets promotion "
                "requirements."
            ),

            "accuracy_improvement": (
                improvement
            ),

        }


    # ==========================================
    # Backup Current Champion
    # ==========================================

    def backup_champion(self):

        os.makedirs(
            self.backup_directory,
            exist_ok=True,
        )


        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )


        backup_path = os.path.join(

            self.backup_directory,

            f"champion_{timestamp}.pkl"

        )


        shutil.copy2(

            self.champion_path,

            backup_path

        )


        return backup_path


    # ==========================================
    # Promote Challenger
    # ==========================================

    def promote_challenger(self):

        if not os.path.exists(
            self.challenger_path
        ):

            raise FileNotFoundError(
                "Challenger model not found."
            )


        if not os.path.exists(
            self.champion_path
        ):

            raise FileNotFoundError(
                "Champion model not found."
            )


        # --------------------------------------
        # Backup Champion
        # --------------------------------------

        backup_path = (
            self.backup_champion()
        )


        # --------------------------------------
        # Replace Champion
        # --------------------------------------

        temp_path = os.path.join(

            self.models_directory,

            "champion_model_temp.pkl"

        )


        shutil.copy2(

            self.challenger_path,

            temp_path

        )


        os.replace(

            temp_path,

            self.champion_path

        )


        return {

            "status": "promoted",

            "backup_path": backup_path,

            "new_champion": (
                "challenger_model.pkl"
            ),

        }


    # ==========================================
    # Rollback
    # ==========================================

    def rollback(
        self,
        backup_path,
    ):

        if not os.path.exists(
            backup_path
        ):

            raise FileNotFoundError(
                "Backup model not found."
            )


        shutil.copy2(

            backup_path,

            self.champion_path

        )


        return {

            "status": "rollback_completed",

            "restored_from": backup_path,

        }