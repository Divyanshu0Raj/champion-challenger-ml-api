import mysql.connector

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)


# ==========================================
# MySQL Configuration
# ==========================================

DB_CONFIG = {

    "host": "localhost",

    "user": "root",

    "password": "YOUR_MYSQL_PASSWORD",

    "database": "champion_challenger",

}


# ==========================================
# Get Database Connection
# ==========================================

def get_connection():

    return mysql.connector.connect(
        **DB_CONFIG
    )


# ==========================================
# Get Experiment Data
# ==========================================

def get_experiment_data(experiment_id=None):

    connection = None

    try:

        connection = get_connection()

        cursor = connection.cursor(
            dictionary=True
        )

        if experiment_id:

            query = """
                SELECT
                    request_id,
                    experiment_id,
                    timestamp,
                    model_used,
                    prediction,
                    probability,
                    actual_outcome
                FROM predictions
                WHERE experiment_id = %s
                AND actual_outcome IS NOT NULL
                ORDER BY timestamp;
            """

            cursor.execute(
                query,
                (experiment_id,)
            )

        else:

            query = """
                SELECT
                    request_id,
                    experiment_id,
                    timestamp,
                    model_used,
                    prediction,
                    probability,
                    actual_outcome
                FROM predictions
                WHERE actual_outcome IS NOT NULL
                ORDER BY timestamp;
            """

            cursor.execute(query)

        return cursor.fetchall()

    finally:

        if connection:

            cursor.close()

            connection.close()


# ==========================================
# Calculate Metrics
# ==========================================

def calculate_metrics(
    model_name,
    rows
):

    model_rows = [

        row

        for row in rows

        if row["model_used"] == model_name

    ]


    # --------------------------------------
    # No data
    # --------------------------------------

    if not model_rows:

        return {

            "model": model_name,

            "samples": 0,

            "correct": 0,

            "incorrect": 0,

            "accuracy": None,

            "precision": None,

            "recall": None,

            "f1_score": None,

        }


    y_true = [

        row["actual_outcome"]

        for row in model_rows

    ]


    y_pred = [

        row["prediction"]

        for row in model_rows

    ]


    # --------------------------------------
    # Metrics
    # --------------------------------------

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


    correct = sum(

        prediction == actual

        for prediction, actual

        in zip(
            y_pred,
            y_true
        )

    )


    incorrect = (

        len(y_true)

        - correct

    )


    return {

        "model": model_name,

        "samples": len(y_true),

        "correct": correct,

        "incorrect": incorrect,

        "accuracy": round(
            accuracy * 100,
            2
        ),

        "precision": round(
            precision * 100,
            2
        ),

        "recall": round(
            recall * 100,
            2
        ),

        "f1_score": round(
            f1 * 100,
            2
        ),

    }


# ==========================================
# Print Report
# ==========================================

def print_report(
    experiment_id,
    rows
):

    champion = calculate_metrics(
        "champion",
        rows
    )

    challenger = calculate_metrics(
        "challenger",
        rows
    )


    print("\n")

    print("=" * 65)

    print(
        "CHAMPION-CHALLENGER EXPERIMENT REPORT"
    )

    print("=" * 65)


    print(
        f"Experiment ID: {experiment_id or 'ALL'}"
    )

    print(
        f"Total evaluated predictions: {len(rows)}"
    )


    print("\n")

    print("-" * 65)

    print("MODEL PERFORMANCE")

    print("-" * 65)


    print(
        f"{'Metric':<20}"
        f"{'Champion':>15}"
        f"{'Challenger':>15}"
    )

    print("-" * 65)


    print(
        f"{'Samples':<20}"
        f"{champion['samples']:>15}"
        f"{challenger['samples']:>15}"
    )

    print(
        f"{'Correct':<20}"
        f"{champion['correct']:>15}"
        f"{challenger['correct']:>15}"
    )

    print(
        f"{'Incorrect':<20}"
        f"{champion['incorrect']:>15}"
        f"{challenger['incorrect']:>15}"
    )

    print(
        f"{'Accuracy %':<20}"
        f"{champion['accuracy']!s:>15}"
        f"{challenger['accuracy']!s:>15}"
    )

    print(
        f"{'Precision %':<20}"
        f"{champion['precision']!s:>15}"
        f"{challenger['precision']!s:>15}"
    )

    print(
        f"{'Recall %':<20}"
        f"{champion['recall']!s:>15}"
        f"{challenger['recall']!s:>15}"
    )

    print(
        f"{'F1 Score %':<20}"
        f"{champion['f1_score']!s:>15}"
        f"{challenger['f1_score']!s:>15}"
    )


    print("-" * 65)


    # ======================================
    # Determine Winner
    # ======================================

    if (

        champion["accuracy"] is not None

        and challenger["accuracy"] is not None

    ):

        print("\n")

        if (

            challenger["accuracy"]

            > champion["accuracy"]

        ):

            difference = (

                challenger["accuracy"]

                - champion["accuracy"]

            )

            print(
                "🏆 Challenger currently performs better."
            )

            print(
                f"Accuracy improvement: "
                f"+{difference:.2f}%"
            )

        elif (

            champion["accuracy"]

            > challenger["accuracy"]

        ):

            difference = (

                champion["accuracy"]

                - challenger["accuracy"]

            )

            print(
                "🏆 Champion currently performs better."
            )

            print(
                f"Accuracy difference: "
                f"{difference:.2f}%"
            )

        else:

            print(
                "🤝 Both models have the same accuracy."
            )


    print("\n")

    print("=" * 65)


# ==========================================
# Main
# ==========================================

if __name__ == "__main__":

    print(
        "Loading experiment data from MySQL..."
    )


    # --------------------------------------
    # Change this when needed
    # --------------------------------------

    EXPERIMENT_ID = "experiment-001"


    try:

        rows = get_experiment_data(
            EXPERIMENT_ID
        )


        if not rows:

            print(
                "\nNo evaluated predictions found."
            )

            print(
                "Run /predict and /feedback first."
            )

        else:

            print_report(
                EXPERIMENT_ID,
                rows
            )


    except mysql.connector.Error as error:

        print(
            f"\nMySQL error: {error}"
        )