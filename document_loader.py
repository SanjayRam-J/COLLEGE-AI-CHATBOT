import logging
from pathlib import Path

from pypdf import PdfReader

logger = logging.getLogger(__name__)


def load_documents(data_dir):
    """Read every PDF in data_dir and return one record per page.

    Each record: {"text": str, "source": "fees.pdf", "page": 1}
    """
    data_dir = Path(data_dir)
    pdf_files = sorted(data_dir.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in {data_dir}")

    documents = []
    for pdf_path in pdf_files:
        try:
            reader = PdfReader(str(pdf_path))
        except Exception:
            logger.exception("Could not open %s, skipping", pdf_path.name)
            continue

        for page_number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                documents.append(
                    {"text": text, "source": pdf_path.name, "page": page_number}
                )

        logger.info("Loaded %s (%d pages)", pdf_path.name, len(reader.pages))

    return documents