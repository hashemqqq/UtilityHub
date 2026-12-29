import subprocess
from pathlib import Path


SOFFICE_PATH = r"C:\Program Files\LibreOffice\program\soffice.exe"


def convert_word_to_pdf(input_path: Path, output_path: Path, profile_dir: Path):
    command = [
        SOFFICE_PATH,
        "--headless",
        f"-env:UserInstallation={profile_dir.as_uri()}",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_path.parent),
        str(input_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=60
    )

    if result.returncode != 0 or not output_path.exists():
        raise RuntimeError("Word to PDF conversion failed.")