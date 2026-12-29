
import logging
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from starlette.templating import Jinja2Templates
from yt_dlp.utils import DownloadError

from app.converters.youtube_downloader import download_youtube


logger = logging.getLogger(__name__)

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/youtube-downloader")
async def youtube_downloader_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="youtube_downloader.html",
        context={}
    )


@router.post("/youtube/download")
def youtube_download_endpoint(
    url: str = Form(...),
    output_format: str = Form(...)
):
    url = url.strip()
    output_format = output_format.lower()

    if not url:
        raise HTTPException(
            status_code=400,
            detail="Please enter a YouTube URL."
        )

    if output_format not in {"mp3", "mp4"}:
        raise HTTPException(
            status_code=400,
            detail="Please select MP3 or MP4."
        )

    temp_dir = Path(tempfile.mkdtemp())
    response_ready = False

    try:
        output_path = download_youtube(
            url=url,
            output_dir=temp_dir,
            output_format=output_format
        )

        response = FileResponse(
            path=output_path,
            media_type=(
                "audio/mpeg" if output_format == "mp3"
                else "video/mp4"
            ),
            filename=output_path.name,
            background=BackgroundTask(
                shutil.rmtree,
                temp_dir,
                ignore_errors=True
            )
        )

        response_ready = True
        return response

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except DownloadError as error:
        logger.warning("yt-dlp download failed: %s", error)

        error_message = str(error)

        if "Sign in to confirm you're not a bot" in error_message:
            message = "YouTube is refusing automated access."

        elif "Video unavailable" in error_message:
            message = "This video is unavailable."

        elif "Private video" in error_message:
            message = "This video is private."

        elif "HTTP Error 429" in error_message:
            message = "Too many requests. Please try again later."

        else:
            message = "YouTube download failed. Check the server log."

        raise HTTPException(status_code=400, detail=message)

    except Exception:
        logger.exception("Unexpected YouTube downloader error")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Check the server terminal."
        )

    finally:
        if not response_ready:
            shutil.rmtree(temp_dir, ignore_errors=True)
