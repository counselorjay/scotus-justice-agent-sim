from __future__ import annotations

from datetime import date


SEAT_START_DATES = {
    "john_roberts": date(2005, 9, 29),
    "clarence_thomas": date(1991, 10, 23),
    "samuel_alito": date(2006, 1, 31),
    "sonia_sotomayor": date(2009, 8, 8),
    "elena_kagan": date(2010, 8, 7),
    "neil_gorsuch": date(2017, 4, 10),
    "brett_kavanaugh": date(2018, 10, 6),
    "amy_coney_barrett": date(2020, 10, 27),
    "ketanji_brown_jackson": date(2022, 6, 30),
}


def parse_date(value: str) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        try:
            return date(int(value[:4]), 1, 1)
        except (ValueError, TypeError):
            return None


def years_on_court(justice_slug: str, as_of: date) -> float | None:
    start = SEAT_START_DATES.get(justice_slug)
    if not start:
        return None
    return (as_of - start).days / 365.25


def cohort_label(justice_slug: str, as_of: date, cold_start_years: float = 3.0) -> str:
    years = years_on_court(justice_slug, as_of)
    if years is None:
        return "unknown"
    if years < 0:
        return "not_seated"
    if years < cold_start_years:
        return "cold_start"
    return "mature"

