
import shutil
import tempfile
from pathlib import Path
import subprocess
from app.converters.compress_pdf import compress_pdf

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from starlette.templating import Jinja2Templates

from app.converters.word_to_pdf import convert_word_to_pdf
from app.converters.pdf_to_word import convert_pdf_to_word


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


@router.get("/word-to-pdf")
async def word_to_pdf_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="word_to_pdf.html",
        context={}
    )


@router.get("/pdf-to-word")
async def pdf_to_word_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pdf_to_word.html",
        context={}
    )
@router.get("/compress-pdf")
async def compress_pdf_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="compress_pdf.html",
        context={}
    )


@router.post("/convert/word-to-pdf")
def word_to_pdf(file: UploadFile = File(...)):
    if Path(file.filename or "").suffix.lower() != ".docx":
        raise HTTPException(
            status_code=400,
            detail="Please upload a Word document (.docx)."
        )

    temp_dir = Path(tempfile.mkdtemp())
    input_dir = temp_dir / "input"
    output_dir = temp_dir / "output"
    profile_dir = temp_dir / "profile"

    input_dir.mkdir()
    output_dir.mkdir()

    input_path = input_dir / "document.docx"
    output_path = output_dir / "document.pdf"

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

        convert_word_to_pdf(input_path, output_path, profile_dir)

        response = FileResponse(
            path=output_path,
            media_type="application/pdf",
            filename=f"{Path(file.filename).stem}.pdf",
            background=BackgroundTask(
                shutil.rmtree,
                temp_dir,
                ignore_errors=True
            )
        )

        response_ready = True
        return response

    except __import__("subprocess").TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Conversion timed out. Please try a smaller document."
        )

    except RuntimeError:
        raise HTTPException(
            status_code=500,
            detail="Conversion failed. Please check that the Word file is valid."
        )

    finally:
        file.file.close()

        if not response_ready:
            shutil.rmtree(temp_dir, ignore_errors=True)


@router.post("/convert/pdf-to-word")
def pdf_to_word(file: UploadFile = File(...)):
    if Path(file.filename or "").suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    temp_dir = Path(tempfile.mkdtemp())
    input_dir = temp_dir / "input"
    output_dir = temp_dir / "output"

    input_dir.mkdir()
    output_dir.mkdir()

    input_path = input_dir / "document.pdf"
    output_path = output_dir / "document.docx"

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
            convert_pdf_to_word(input_path, output_path)
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="Conversion failed. Please check that the PDF is valid."
            )

        response = FileResponse(
            path=output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=f"{Path(file.filename).stem}.docx",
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
@router.post("/convert/compress-pdf")
def compress_pdf_endpoint(
    file: UploadFile = File(...),
    quality: str = "ebook"
):
    if Path(file.filename or "").suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    if quality not in ["screen", "ebook", "printer"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid compression quality."
        )

    temp_dir = Path(tempfile.mkdtemp())
    input_dir = temp_dir / "input"
    output_dir = temp_dir / "output"

    input_dir.mkdir()
    output_dir.mkdir()

    input_path = input_dir / "document.pdf"
    output_path = output_dir / "document.pdf"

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

        compress_pdf(input_path, output_path, quality)

        response = FileResponse(
            path=output_path,
            media_type="application/pdf",
            filename=f"{Path(file.filename).stem}_compressed.pdf",
            background=BackgroundTask(
                shutil.rmtree,
                temp_dir,
                ignore_errors=True
            )
        )

        response_ready = True
        return response

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=504,
            detail="Compression timed out. Please try a smaller PDF."
        )

    except RuntimeError:
        raise HTTPException(
            status_code=500,
            detail="Compression failed. Please check that the PDF is valid."
        )

    finally:
        file.file.close()

        if not response_ready:
            shutil.rmtree(temp_dir, ignore_errors=True)