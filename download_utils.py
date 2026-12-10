
import os
from datetime import datetime


def download_filename(original_filename):

    name, extension = os.path.splitext(
        original_filename
    )

    timestamp = datetime.now().strftime(
        "%d%m%Y%H%M%S"
    )

    return f"{name}_{timestamp}{extension}"
