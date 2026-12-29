
import re
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp


ALLOWED_DOMAINS = {
    "x.com",
    "www.x.com",
    "mobile.x.com",
    "twitter.com",
    "www.twitter.com",
    "mobile.twitter.com",
}


def validate_x_url(url: str) -> str:
    url = url.strip()

    try:
        parsed = urlparse(url)

        if parsed.scheme not in {"http", "https"}:
            raise ValueError("Please enter a valid X post URL.")

        if parsed.hostname not in ALLOWED_DOMAINS:
            raise ValueError("Please enter a valid X or Twitter URL.")

        if parsed.username or parsed.password:
            raise ValueError("Invalid URL.")

        if not re.search(r"/[^/]+/status/\d+", parsed.path):
            raise ValueError("This doesn't look like a valid X post URL.")

        return url

    except ValueError:
        raise

    except Exception:
        raise ValueError("Invalid X post URL.")


def download_x_media(url: str, output_dir: Path) -> list[Path]:
    url = validate_x_url(url)

    output_dir.mkdir(parents=True, exist_ok=True)

    options = {
        "outtmpl": str(output_dir / "%(id)s_%(autonumber)03d.%(ext)s"),
        "format": "best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "noplaylist": False,
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 3,
        "overwrites": True,
    }

    with yt_dlp.YoutubeDL(options) as downloader:
        downloader.download([url])

    files = sorted(
        file for file in output_dir.iterdir()
        if file.is_file()
        and file.suffix.lower() == ".mp4"
        and not file.name.endswith(".part")
    )

    if not files:
        raise RuntimeError(
            "No downloadable videos or GIFs were found in this post."
        )

    return files
