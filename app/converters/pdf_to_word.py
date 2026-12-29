
from pathlib import Path
from pdf2docx import Converter


def convert_pdf_to_word(input_path: Path, output_path: Path):
    converter = Converter(str(input_path))

    try:
        converter.convert(str(output_path))
    finally:
        converter.close()

    if not output_path.exists():
        raise RuntimeError("PDF to Word conversion failed.")
