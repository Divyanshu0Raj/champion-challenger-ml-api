
import random

from app.core.config import (
    CHALLENGER_TRAFFIC_PERCENT
)


class TrafficRouter:

    def __init__(self):

        self.challenger_percentage = (
            CHALLENGER_TRAFFIC_PERCENT
        )


    def choose_model(self):

        random_value = random.random()

        if (
            random_value
            < self.challenger_percentage
        ):

            return "challenger"

        return "champion"