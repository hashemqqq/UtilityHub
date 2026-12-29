
from pathlib import Path
from PIL import Image, ImageOps


SUPPORTED_FORMATS = {
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "png": "PNG",
    "webp": "WEBP"
}


def convert_image(
    input_path: Path,
    output_path: Path,
    output_format: str,
    quality: int = 85
):
    output_format = output_format.lower()

    if output_format not in SUPPORTED_FORMATS:
        raise ValueError("Unsupported output format.")

    image_format = SUPPORTED_FORMATS[output_format]

    with Image.open(input_path) as original:
        image = ImageOps.exif_transpose(original)

        if image_format == "JPEG":
            # JPEG does not support transparency.
            if image.mode in ("RGBA", "LA") or (
                image.mode == "P" and "transparency" in image.info
            ):
                image = image.convert("RGBA")
                background = Image.new("RGB", image.size, "white")
                background.paste(image, mask=image.getchannel("A"))
                image = background
            else:
                image = image.convert("RGB")

            image.save(
                output_path,
                format="JPEG",
                quality=quality,
                optimize=True
            )

        elif image_format == "WEBP":
            image.save(
                output_path,
                format="WEBP",
                quality=quality,
                method=6
            )

        else:
            image.save(
                output_path,
                format="PNG",
                optimize=True
            )

    if not output_path.exists():
        raise RuntimeError("Image conversion failed.")
