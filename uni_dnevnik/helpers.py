from datetime import date, datetime
from functools import wraps

LOG_FILE = "log.txt"


class DnevnikError(Exception):
    pass


class InvalidGradeError(DnevnikError):
    pass


class LoginError(DnevnikError):
    pass


def log_action(text):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(f"{datetime.now():%d.%m.%Y %H:%M:%S} - {text}\n")
            return result
        return wrapper
    return decorator


def parse_date(text):
    try:
        day = datetime.strptime(text.strip(), "%d.%m.%Y").date()
    except ValueError:
        raise DnevnikError("Датата трябва да е във вида ДД.ММ.ГГГГ")
    if day > date.today():
        raise DnevnikError("Датата не може да е в бъдещето")
    return day.isoformat()


def show_date(iso_text):
    year, month, day = iso_text.split("-")
    return f"{day}.{month}.{year}"


def today():
    return f"{date.today():%d.%m.%Y}"
