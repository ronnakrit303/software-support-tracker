from datetime import datetime

from support_tracker.lifecycle import BANGKOK

MONTHS_TH = (
    "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
    "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม",
)
MONTHS_EN = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)


def translate(lang: str, thai: str, english: str) -> str:
    return english if lang == "en" else thai


def date_text(lang: str, raw: str) -> str:
    year, month, *day = raw.split("-")
    months = MONTHS_EN if lang == "en" else MONTHS_TH
    label = f"{months[int(month) - 1]} {year}"
    return f"{int(day[0])} {label}" if day else label


def timestamp_text(lang: str, value: datetime) -> str:
    local = value.astimezone(BANGKOK)
    suffix = translate(lang, " น.", "")
    return f"{date_text(lang, local.date().isoformat())} · {local:%H:%M}{suffix}"
