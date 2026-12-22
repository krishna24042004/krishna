from io import BytesIO

import zxingcpp
from PIL import Image, UnidentifiedImageError


MAX_QR_IMAGE_BYTES = 5 * 1024 * 1024
MAX_QR_IMAGE_PIXELS = 16_000_000
ALLOWED_IMAGE_FORMATS = {"PNG", "JPEG", "WEBP"}


class QRImageError(ValueError):
    pass


def extract_qr_url(image_bytes: bytes) -> str:
    if not image_bytes:
        raise QRImageError("The uploaded image is empty.")
    if len(image_bytes) > MAX_QR_IMAGE_BYTES:
        raise QRImageError("Image must not exceed 5 MB.")

    try:
        with Image.open(BytesIO(image_bytes)) as image:
            if image.format not in ALLOWED_IMAGE_FORMATS:
                raise QRImageError("Upload a PNG, JPEG, or WEBP image.")
            if image.width * image.height > MAX_QR_IMAGE_PIXELS:
                raise QRImageError("Image dimensions are too large to process.")
            image.load()
            barcodes = zxingcpp.read_barcodes(
                image,
                formats=zxingcpp.BarcodeFormat.QRCode,
            )
    except QRImageError:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise QRImageError("The uploaded file is not a valid supported image.") from error

    if not barcodes:
        raise QRImageError("No readable QR code was found in the image.")
    if len(barcodes) != 1:
        raise QRImageError("Upload an image containing exactly one QR code.")

    url = barcodes[0].text.strip()
    if not url:
        raise QRImageError("The QR code does not contain readable text.")
    return url
