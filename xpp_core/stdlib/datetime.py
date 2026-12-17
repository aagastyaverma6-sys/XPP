"""
datetime - Date, Time, Parsing, Arithmetic & Humanize Module for X++ v0.5.0
"""

import datetime as _dt
from . import XModule


class DateTime:
    def __init__(self, dt_obj=None):
        self._dt = dt_obj if isinstance(dt_obj, _dt.datetime) else _dt.datetime.now()

    @property
    def year(self): return self._dt.year
    @property
    def month(self): return self._dt.month
    @property
    def day(self): return self._dt.day
    @property
    def hour(self): return self._dt.hour
    @property
    def minute(self): return self._dt.minute
    @property
    def second(self): return self._dt.second
    @property
    def microsecond(self): return self._dt.microsecond
    @property
    def weekday(self): return self._dt.weekday()

    def strftime(self, fmt="%Y-%m-%d %H:%M:%S"):
        return self._dt.strftime(fmt)

    def format(self, fmt="%Y-%m-%d %H:%M:%S"):
        return self._dt.strftime(fmt)

    def iso(self):
        return self._dt.isoformat()

    def isoformat(self):
        return self._dt.isoformat()

    def timestamp(self):
        return self._dt.timestamp()

    def weekday_name(self):
        return self._dt.strftime("%A")

    def is_weekend(self):
        return self._dt.weekday() >= 5

    def add_days(self, days):
        return DateTime(self._dt + _dt.timedelta(days=days))

    def add_hours(self, hours):
        return DateTime(self._dt + _dt.timedelta(hours=hours))

    def add_minutes(self, minutes):
        return DateTime(self._dt + _dt.timedelta(minutes=minutes))

    def add_seconds(self, seconds):
        return DateTime(self._dt + _dt.timedelta(seconds=seconds))

    def diff_seconds(self, other):
        o = other._dt if isinstance(other, DateTime) else other
        return (self._dt - o).total_seconds()

    def diff_days(self, other):
        return self.diff_seconds(other) / 86400.0

    def start_of_day(self):
        return DateTime(self._dt.replace(hour=0, minute=0, second=0, microsecond=0))

    def end_of_day(self):
        return DateTime(self._dt.replace(hour=23, minute=59, second=59, microsecond=999999))

    def __str__(self):
        return self._dt.strftime("%Y-%m-%d %H:%M:%S")

    def __repr__(self):
        return f"<DateTime '{self}'>"


def now():
    return DateTime(_dt.datetime.now())


def utcnow():
    return DateTime(_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None))


def today():
    return DateTime(_dt.datetime.now()).start_of_day()


def from_timestamp(ts):
    return DateTime(_dt.datetime.fromtimestamp(ts))


def create(year, month, day, hour=0, minute=0, second=0):
    return DateTime(_dt.datetime(year, month, day, hour, minute, second))


def parse(text, fmt=None):
    if fmt:
        return DateTime(_dt.datetime.strptime(text, fmt))
    for candidate in (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
    ):
        try:
            return DateTime(_dt.datetime.strptime(text, candidate))
        except ValueError:
            pass
    return DateTime(_dt.datetime.fromisoformat(text))


def timedelta(days=0, hours=0, minutes=0, seconds=0):
    return _dt.timedelta(days=days, hours=hours, minutes=minutes, seconds=seconds)


def is_leap_year(year):
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def date_range(start, end, step_days=1):
    cur = start if isinstance(start, DateTime) else parse(str(start))
    end_dt = end if isinstance(end, DateTime) else parse(str(end))
    out = []
    while cur.timestamp() <= end_dt.timestamp():
        out.append(cur)
        cur = cur.add_days(step_days)
    return out


def humanize(dt_obj):
    dt = dt_obj._dt if isinstance(dt_obj, DateTime) else dt_obj
    diff = (_dt.datetime.now() - dt).total_seconds()
    future = diff < 0
    s = abs(diff)
    if s < 60:
        label = f"{int(s)}s"
    elif s < 3600:
        label = f"{int(s // 60)}m"
    elif s < 86400:
        label = f"{int(s // 3600)}h"
    else:
        label = f"{int(s // 86400)}d"
    return f"in {label}" if future else f"{label} ago"


EXPORT = XModule(
    "datetime",
    DateTime=DateTime, now=now, utcnow=utcnow, today=today,
    from_timestamp=from_timestamp, create=create, parse=parse,
    timedelta=timedelta, is_leap_year=is_leap_year,
    date_range=date_range, humanize=humanize,
)
