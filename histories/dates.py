"""Dates can be a day, a month or only a year. These are the only rules for turning them into days."""
import re
from datetime import date

FORMS = {"day": r"\d{4}-\d{2}-\d{2}", "month": r"\d{4}-\d{2}", "year": r"\d{4}"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LONG_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]
DAYS_IN_A_MONTH = 30.4375  # 365.25 / 12


def precision(text):
    """'day', 'month' or 'year', or None when the text is not a real date."""
    for name, form in FORMS.items():
        if re.fullmatch(form, text or "", re.ASCII):
            try:
                as_day(text)
            except ValueError:
                return None
            return name
    return None


def as_day(text):
    """A year alone counts as 1 July, and a month alone as the 15th."""
    parts = [int(x) for x in text.split("-")]
    if len(parts) == 1:
        return date(parts[0], 7, 1)
    if len(parts) == 2:
        return date(parts[0], parts[1], 15)
    return date(*parts)


def months_between(start, end):
    return round((end - start).days / DAYS_IN_A_MONTH, 1)


def in_words(text, long=False):
    """2026-12-16 becomes '16 Dec 2026'. Only the parts that are known are shown."""
    if not text:
        return None
    parts = text.split("-")
    words = [parts[0]]
    if len(parts) > 1:
        words.insert(0, (LONG_MONTHS if long else MONTHS)[int(parts[1]) - 1])
    if len(parts) > 2:
        words.insert(0, str(int(parts[2])))
    return " ".join(words)
