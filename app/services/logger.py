import json
import mysql.connector

from mysql.connector import Error


class PredictionLogger:

    def __init__(self):

        self.db_config = {
            "host": "localhost",
            "user": "root",
            "password": "YOUR_MYSQL_PASSWORD",
            "database": "champion_challenger",
        }


        self._test_connection()


    def _get_connection(self):

        return mysql.connector.connect(
            **self.db_config
        )


    def _test_connection(self):

        try:

            connection = self._get_connection()

            if connection.is_connected():

                print(
                    "MySQL connection successful."
                )

            connection.close()

        except Error as error:

            print(
                f"MySQL connection failed: {error}"
            )

            raise


    def log_prediction(
        self,
        request_id,
        experiment_id,
        timestamp,
        model_used,
        input_features,
        prediction,
        probability,
    ):
        connection = None

        try:

            connection = self._get_connection()

            cursor = connection.cursor()

            query = """
                INSERT INTO predictions (
                    request_id,
                    experiment_id,
                    timestamp,
                    model_used,
                    input_features,
                    prediction,
                    probability,
                    actual_outcome
                )
                VALUES (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    NULL
                )
            """

            values = (
                request_id,
                experiment_id,
                timestamp,
                model_used,
                json.dumps(input_features),
                prediction,
                probability,
            )

            cursor.execute(
                query,
                values
            )

            connection.commit()

        except Error as error:

            if connection:
                connection.rollback()

            raise RuntimeError(
                f"Failed to log prediction: {error}"
            )

        finally:

            if connection:

                cursor.close()
                connection.close()


    def update_outcome(
        self,
        request_id,
        actual_outcome,
    ):

        connection = None

        try:

            connection = self._get_connection()

            cursor = connection.cursor()

            query = """
                UPDATE predictions

                SET actual_outcome = %s

                WHERE request_id = %s
            """

            cursor.execute(
                query,
                (
                    actual_outcome,
                    request_id,
                )
            )

            connection.commit()

            return cursor.rowcount

        except Error as error:

            if connection:
                connection.rollback()

            raise RuntimeError(
                f"Failed to update outcome: {error}"
            )

        finally:

            if connection:

                cursor.close()
                connection.close()