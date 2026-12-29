
import shutil
from pathlib import Path
from urllib.parse import urlparse, parse_qs

import yt_dlp


ALLOWED_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
}


def clean_youtube_url(url: str) -> str:
    parsed = urlparse(url.strip())

    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Invalid URL.")

    if parsed.hostname not in ALLOWED_DOMAINS:
        raise ValueError("Please provide a valid YouTube URL.")

    if parsed.username or parsed.password:
        raise ValueError("Invalid URL.")

    video_id = None

    if parsed.hostname in {"youtu.be", "www.youtu.be"}:
        video_id = parsed.path.strip("/").split("/")[0]

    else:
        video_id = parse_qs(parsed.query).get("v", [None])[0]

        if not video_id:
            parts = parsed.path.strip("/").split("/")

            if len(parts) >= 2 and parts[0] in {
                "shorts", "live", "embed"
            }:
                video_id = parts[1]

    if not video_id:
        raise ValueError("Could not identify a YouTube video.")

    return f"https://www.youtube.com/watch?v={video_id}"


def download_youtube(
    url: str,
    output_dir: Path,
    output_format: str
) -> Path:

    url = clean_youtube_url(url)
    output_format = output_format.lower()

    if output_format not in {"mp3", "mp4"}:
        raise ValueError("Unsupported output format.")

    ffmpeg_path = shutil.which("ffmpeg")

    if not ffmpeg_path:
        raise RuntimeError("FFmpeg could not be found.")

    options = {
        "outtmpl": str(output_dir / "%(title).180B.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "ffmpeg_location": str(Path(ffmpeg_path).parent),
        "socket_timeout": 30,
        "retries": 3,
        "max_filesize": 500 * 1024 * 1024,
        "js_runtimes": {
        "node": {
        "path": r"C:\Program Files\nodejs\node.exe"
             }
        },
    }

    if output_format == "mp3":
        options.update({
            "format": "bestaudio/best",
            "postprocessors": [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        })

    else:
        options.update({
            "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]",
            "merge_output_format": "mp4",
        })

    with yt_dlp.YoutubeDL(options) as downloader:
        downloader.download([url])

    output_files = list(output_dir.glob(f"*.{output_format}"))

    if not output_files:
        raise RuntimeError(
            f"The {output_format.upper()} file could not be generated."
        )

    return output_files[0]
