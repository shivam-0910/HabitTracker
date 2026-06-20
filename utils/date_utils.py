"""
Date Utilities - Helper functions for date operations
"""
from datetime import date, datetime, timedelta
from typing import List


def today() -> date:
    """Get today's date"""
    return date.today()


def yesterday() -> date:
    """Get yesterday's date"""
    return date.today() - timedelta(days=1)


def days_ago(n: int) -> date:
    """Get date n days ago"""
    return date.today() - timedelta(days=n)


def days_from_now(n: int) -> date:
    """Get date n days from now"""
    return date.today() + timedelta(days=n)


def is_today(check_date: date) -> bool:
    """Check if given date is today"""
    return check_date == date.today()


def is_yesterday(check_date: date) -> bool:
    """Check if given date is yesterday"""
    return check_date == yesterday()


def days_between(start_date: date, end_date: date) -> int:
    """Calculate number of days between two dates"""
    return abs((end_date - start_date).days)


def date_range(start_date: date, end_date: date) -> List[date]:
    """Generate list of dates between start and end (inclusive)"""
    dates = []
    current = start_date
    while current <= end_date:
        dates.append(current)
        current += timedelta(days=1)
    return dates


def get_week_start(check_date: date = None) -> date:
    """Get start of week (Monday) for given date"""
    if check_date is None:
        check_date = today()
    return check_date - timedelta(days=check_date.weekday())


def get_week_end(check_date: date = None) -> date:
    """Get end of week (Sunday) for given date"""
    if check_date is None:
        check_date = today()
    return get_week_start(check_date) + timedelta(days=6)


def get_month_start(check_date: date = None) -> date:
    """Get first day of month"""
    if check_date is None:
        check_date = today()
    return check_date.replace(day=1)


def get_month_end(check_date: date = None) -> date:
    """Get last day of month"""
    if check_date is None:
        check_date = today()
    next_month = check_date.replace(day=28) + timedelta(days=4)
    return next_month - timedelta(days=next_month.day)


def get_year_start(check_date: date = None) -> date:
    """Get first day of year"""
    if check_date is None:
        check_date = today()
    return check_date.replace(month=1, day=1)


def get_year_end(check_date: date = None) -> date:
    """Get last day of year"""
    if check_date is None:
        check_date = today()
    return check_date.replace(month=12, day=31)


def format_date(check_date: date, format_str: str = "%Y-%m-%d") -> str:
    """Format date as string"""
    return check_date.strftime(format_str)


def parse_date(date_str: str, format_str: str = "%Y-%m-%d") -> date:
    """Parse date from string"""
    return datetime.strptime(date_str, format_str).date()


def get_weekday_name(check_date: date = None) -> str:
    """Get weekday name (e.g., 'Monday')"""
    if check_date is None:
        check_date = today()
    return check_date.strftime("%A")


def get_month_name(check_date: date = None) -> str:
    """Get month name (e.g., 'January')"""
    if check_date is None:
        check_date = today()
    return check_date.strftime("%B")


def is_consecutive(date1: date, date2: date) -> bool:
    """Check if two dates are consecutive (one day apart)"""
    return abs((date2 - date1).days) == 1


def get_last_n_days(n: int) -> List[date]:
    """Get list of last n days including today"""
    return [days_ago(i) for i in range(n-1, -1, -1)]