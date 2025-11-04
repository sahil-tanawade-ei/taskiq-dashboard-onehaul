import datetime

from dateutil import parser
from rapidfuzz import fuzz, process


class FuzzyMatcher:
    def __init__(self, choices=None):
        self.choices = choices

    def get_best_match(self, query, scorer=fuzz.ratio, threshold=60):
        result = process.extractOne(query, self.choices, scorer=scorer)
        if result and result[1] >= threshold:
            return result[0]
        return None

    @staticmethod
    def get_valid_date(query, fuzzy=True):
        try:
            date = parser.parse(query, fuzzy=fuzzy).date()
            dt_utc = datetime.datetime.combine(date, datetime.time(0, 0)).replace(tzinfo=datetime.timezone.utc)
            date = dt_utc.strftime('%Y-%m-%dT%H:%M:%S.000Z')
        except:
            date = None
        return date
