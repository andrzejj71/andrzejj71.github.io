"""Czas wschodni USA (ET) z czasem letnim – bez zależności od pakietu tzdata."""
from datetime import datetime, timedelta, timezone


def _nth_sunday(year, month, n):
    """Data n-tej niedzieli miesiąca (1 = pierwsza)."""
    d = datetime(year, month, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def et_offset_hours(d_utc):
    """Przesunięcie czasu wschodniego USA względem UTC: −4 h w czasie letnim, −5 h w zimowym.
    Reguła USA: od 2. niedzieli marca 2:00 (7:00 UTC) do 1. niedzieli listopada 2:00 (6:00 UTC).
    Liczone ręcznie, żeby nie wymagać pakietu tzdata (na Windows zoneinfo bez niego nie działa)."""
    naive = d_utc.replace(tzinfo=None)
    start = _nth_sunday(naive.year, 3, 2) + timedelta(hours=7)
    end = _nth_sunday(naive.year, 11, 1) + timedelta(hours=6)
    return -4 if start <= naive < end else -5


def et_date(ts):
    """Data meczu w czasie wschodnim USA (ET), z uwzględnieniem czasu letniego."""
    if len(str(ts)) <= 10:          # sama data bez godziny – nic do przeliczania
        return str(ts)[:10]
    try:
        d = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except Exception:
        return str(ts)[:10]
    if d.tzinfo is not None:
        d = d.astimezone(timezone.utc)
    return (d + timedelta(hours=et_offset_hours(d))).strftime("%Y-%m-%d")


def days_between(a, b):
    """Liczba dni między datami 'RRRR-MM-DD' (b - a)."""
    return (datetime.strptime(b, "%Y-%m-%d") - datetime.strptime(a, "%Y-%m-%d")).days
