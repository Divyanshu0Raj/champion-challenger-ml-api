import mysql.connector

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)


class ModelEvaluator:

    def __init__(self):

        self.db_config = {
            "host": "localhost",
            "user": "root",
            "password": "YOUR_MYSQL_PASSWORD",
            "database": "champion_challenger",
        }


    # ======================================
    # Database Connection
    # ======================================

    def _get_connection(self):

        return mysql.connector.connect(
            **self.db_config
        )


    # ======================================
    # Get Evaluated Predictions
    # ======================================

    def _get_model_predictions(
        self,
        model_name,
    ):

        connection = None

        try:

            connection = self._get_connection()

            cursor = connection.cursor(
                dictionary=True
            )

            query = """
                SELECT
                    prediction,
                    actual_outcome
                FROM predictions
                WHERE model_used = %s
                AND actual_outcome IS NOT NULL
            """

            cursor.execute(
                query,
                (model_name,)
            )

            results = cursor.fetchall()

            return results

        finally:

            if connection:

                cursor.close()
                connection.close()


    # ======================================
    # Calculate Metrics
    # ======================================

    def evaluate_model(
        self,
        model_name,
    ):

        results = self._get_model_predictions(
            model_name
        )

        # ----------------------------------
        # No data
        # ----------------------------------

        if not results:

            return {
                "model": model_name,
                "samples": 0,
                "accuracy": None,
                "precision": None,
                "recall": None,
                "f1_score": None,
            }


        # ----------------------------------
        # Extract predictions and outcomes
        # ----------------------------------

        y_pred = [
            row["prediction"]
            for row in results
        ]

        y_true = [
            row["actual_outcome"]
            for row in results
        ]


        # ----------------------------------
        # Calculate metrics
        # ----------------------------------

        accuracy = accuracy_score(
            y_true,
            y_pred
        )

        precision = precision_score(
            y_true,
            y_pred,
            pos_label="approved",
            zero_division=0,
        )

        recall = recall_score(
            y_true,
            y_pred,
            pos_label="approved",
            zero_division=0,
        )

        f1 = f1_score(
            y_true,
            y_pred,
            pos_label="approved",
            zero_division=0,
        )


        # ----------------------------------
        # Return results
        # ----------------------------------

        return {

            "model": model_name,

            "samples": len(results),

            "accuracy": round(
                float(accuracy),
                4
            ),

            "precision": round(
                float(precision),
                4
            ),

            "recall": round(
                float(recall),
                4
            ),

            "f1_score": round(
                float(f1),
                4
            ),
        }


    # ======================================
    # Compare Both Models
    # ======================================

    def compare_models(self):

        champion_metrics = (
            self.evaluate_model(
                "champion"
            )
        )

        challenger_metrics = (
            self.evaluate_model(
                "challenger"
            )
        )

        return {

            "champion": champion_metrics,

            "challenger": challenger_metrics,
        }