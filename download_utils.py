
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path


def download_filename(original_filename):
    """
    Generate filename in this format:
    Stock_Analysis_DDMMYYYY_HHMMSS.csv
    """

    # Indian Standard Time
    now = datetime.now(ZoneInfo("Asia/Kolkata"))

    timestamp = now.strftime("%d%m%Y_%H%M%S")

    path = Path(original_filename)

    filename = path.stem
    extension = path.suffix

    return f"{filename}_{timestamp}{extension}"
