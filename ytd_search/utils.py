from datetime import datetime

def format_number(num):
    if num == 'N/A' or num is None:
        return 'N/A'
    try:
        num = int(num)
        if num >= 1_000_000:
            return f"{num / 1_000_000:.1f}M"
        elif num >= 1_000:
            return f"{num / 1_000:.1f}K"
        return str(num)
    except:
        return str(num)

def format_duration(seconds):
    if seconds is None or seconds == 'N/A':
        return 'N/A'
    try:
        seconds = int(float(seconds))
        m, s = divmod(seconds, 60)
        h, m = divmod(m, 60)
        return f"{h:02d}:{m:02d}:{s:02d}"
    except (ValueError, TypeError):
        return str(seconds)

def format_date(date_str):
    if not date_str or date_str == 'N/A':
        return 'N/A'
    try:
        if len(date_str) == 8 and date_str.isdigit():
            dt = datetime.strptime(date_str, "%Y%m%d")
            return dt.strftime("%Y-%m-%d")
        return date_str
    except Exception:
        return str(date_str)
