
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Form, Request, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from PIL import UnidentifiedImageError

from app.converters.image_converter import convert_image


router = APIRouter()

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

SUPPORTED_INPUTS = {".jpg", ".jpeg", ".png", ".webp"}


@router.get("/image-converter")
async def image_converter_page(request: Request):
    from starlette.templating import Jinja2Templates

    templates = Jinja2Templates(directory="app/templates")

    return templates.TemplateResponse(
        request=request,
        name="image_converter.html",
        context={}
    )


@router.post("/convert/image")
def convert_image_endpoint(
    file: UploadFile = File(...),
    output_format: str = Form(...),
    quality: int = Form(85)
):
    if Path(file.filename or "").suffix.lower() not in SUPPORTED_INPUTS:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPG, PNG or WEBP image."
        )

    if output_format.lower() not in {"jpg", "png", "webp"}:
        raise HTTPException(
            status_code=400,
            detail="Unsupported output format."
        )

    if not 1 <= quality <= 100:
        raise HTTPException(
            status_code=400,
            detail="Quality must be between 1 and 100."
        )

    temp_dir = Path(tempfile.mkdtemp())
    input_dir = temp_dir / "input"
    output_dir = temp_dir / "output"

    input_dir.mkdir()
    output_dir.mkdir()

    input_path = input_dir / "original_image"
    output_path = output_dir / f"converted.{output_format}"

    response_ready = False

    try:
        total_size = 0

        with open(input_path, "wb") as destination:
            while True:
                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File is too large. Maximum size is 20 MB."
                    )

                destination.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        try:
            convert_image(
                input_path,
                output_path,
                output_format,
                quality
            )
        except (UnidentifiedImageError, OSError, ValueError):
            raise HTTPException(
                status_code=400,
                detail="Unable to convert this image. Please check that the file is valid."
            )

        original_name = Path(file.filename).stem
        extension = "jpg" if output_format == "jpg" else output_format

        response = FileResponse(
            path=output_path,
            media_type={
                "jpg": "image/jpeg",
                "png": "image/png",
                "webp": "image/webp"
            }[output_format],
            filename=f"{original_name}_converted.{extension}",
            background=BackgroundTask(
                shutil.rmtree,
                temp_dir,
                ignore_errors=True
            )
        )

        response_ready = True
        return response

    finally:
        file.file.close()

        if not response_ready:
            shutil.rmtree(temp_dir, ignore_errors=True)
