from pathlib import Path

from langchain_community.document_loaders import (
    PyPDFLoader
)

from langchain_core.documents import Document

from app.core.config import settings

from app.core.exceptions import ValidationError


def load_pdf_documents(
    file_path: str,
    original_filename: str
) -> list[Document]:

    path = Path(file_path)

    if not path.is_file():

        raise FileNotFoundError(
            "Stored PDF file was not found."
        )

    loader = PyPDFLoader(str(path))

    documents = []

    for page in loader.lazy_load():

        if len(documents) >= settings.MAX_PDF_PAGES:

            raise ValidationError(
                "PDF exceeds the maximum page limit."
            )

        # Remove PostgreSQL-incompatible NUL characters
        page.page_content = page.page_content.replace(
            "\x00", ""
        )

        page.metadata["source"] = original_filename

        documents.append(page)

    if not documents:

        raise ValidationError(
            "PDF contains no pages."
        )

    if not any(
        page.page_content.strip()
        for page in documents
    ):

        raise ValidationError(
            "No readable text found in the PDF."
        )

    return documents