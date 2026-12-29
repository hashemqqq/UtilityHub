
import logging
import shutil
import tempfile
import zipfile

from pathlib import Path

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from starlette.templating import Jinja2Templates
from yt_dlp.utils import DownloadError

from app.converters.x_downloader import download_x_media


logger = logging.getLogger(__name__)

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/x-downloader")
async def x_downloader_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="x_downloader.html",
        context={}
    )


@router.post("/x/download")
def x_download_endpoint(url: str = Form(...)):
    if not url.strip():
        raise HTTPException(
            status_code=400,
            detail="Please enter an X post URL."
        )

    temp_dir = Path(tempfile.mkdtemp())
    response_ready = False

    try:
        output_dir = temp_dir / "downloads"
        output_dir.mkdir()

        files = download_x_media(
            url=url,
            output_dir=output_dir
        )

        if len(files) == 1:
            output_path = files[0]
            filename = output_path.name
            media_type = "video/mp4"

        else:
            output_path = temp_dir / "x_media.zip"

            with zipfile.ZipFile(
                output_path,
                "w",
                compression=zipfile.ZIP_DEFLATED
            ) as archive:
                for file in files:
                    archive.write(file, arcname=file.name)

            filename = "x_media.zip"
            media_type = "application/zip"

        response = FileResponse(
            path=output_path,
            media_type=media_type,
            filename=filename,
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
        logger.warning("X download failed: %s", error)

        raise HTTPException(
            status_code=400,
            detail="Could not download this X post. It may be private, unavailable, or contain no accessible video."
        )

    except Exception:
        logger.exception("Unexpected X downloader error")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Check the server terminal."
        )

    finally:
        if not response_ready:
            shutil.rmtree(temp_dir, ignore_errors=True)
