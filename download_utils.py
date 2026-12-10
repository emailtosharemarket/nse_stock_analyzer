
import os
from datetime import datetime
from zoneinfo import ZoneInfo


def download_filename(original_filename):

    name, extension = os.path.splitext(
        original_filename
    )

    # Get current Indian Standard Time
    indian_time = datetime.now(
        ZoneInfo("Asia/Kolkata")
    )

    timestamp = indian_time.strftime(
        "%d%m%Y%H%M%S"
    )

    return f"{name}_{timestamp}_{extension}"
