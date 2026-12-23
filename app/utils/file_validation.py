from pathlib import Path

from app.core.config import settings

from app.core.exceptions import ValidationError


def validate_pdf(
    filename: str,
    file_bytes: bytes
) -> str:

    filename = filename.replace("\\", "/")

    filename = Path(filename).name.strip()

    if not filename:

        raise ValidationError(
            "Filename is required."
        )

    if len(filename) > 255:

        raise ValidationError(
            "Filename is too long."
        )

    if Path(filename).suffix.lower() != ".pdf":

        raise ValidationError(
            "Only PDF files are supported."
        )

    if not file_bytes:

        raise ValidationError(
            "Uploaded file is empty."
        )

    max_size = (
        settings.MAX_UPLOAD_SIZE_MB
        * 1024
        * 1024
    )

    if len(file_bytes) > max_size:

        raise ValidationError(
            f"File cannot exceed "
            f"{settings.MAX_UPLOAD_SIZE_MB} MB."
        )

    if not file_bytes.startswith(b"%PDF-"):

        raise ValidationError(
            "Invalid PDF file signature."
        )

    return filename