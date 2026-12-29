
import subprocess
from pathlib import Path


GHOSTSCRIPT_PATH = r"C:\Program Files\gs\gs10.08.1\bin\gswin64c.exe"


def compress_pdf(
    input_path: Path,
    output_path: Path,
    quality: str = "ebook"
):
    quality_settings = {
        "screen": "/screen",
        "ebook": "/ebook",
        "printer": "/printer"
    }

    if quality not in quality_settings:
        raise ValueError("Invalid compression quality.")

    command = [
        GHOSTSCRIPT_PATH,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        "-dNOPAUSE",
        "-dBATCH",
        "-dQUIET",
        f"-dPDFSETTINGS={quality_settings[quality]}",
        f"-sOutputFile={output_path}",
        str(input_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=120
    )

    if result.returncode != 0 or not output_path.exists():
        raise RuntimeError("PDF compression failed.")
