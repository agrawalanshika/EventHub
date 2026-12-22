from io import BytesIO

from pypdf import PdfReader
from pypdf.errors import PyPdfError


def extract(raw: bytes, demo: bool):
    if not raw.startswith(b"%PDF-"):
        raise ValueError("Not a PDF")
    try:
        reader = PdfReader(BytesIO(raw))
        if reader.is_encrypted or not reader.pages:
            raise ValueError("Encrypted or empty PDF")
        pages = []
        for number, page in enumerate(reader.pages, 1):
            text = page.extract_text() or ""
            marked = "EVENTHUB / DEMONSTRATION ONLY" in " ".join(text.split())
            if marked != demo:
                raise ValueError("Document does not match selected corpus")
            if demo:
                text = text.split("DEMONSTRATION ONLY", 1)[1].split(
                    "Sample content for testing only"
                )[0]
                text = text.strip().replace("\n", ": ", 1)
            text = " ".join(text.split())
            if (
                sum(c.isalpha() for c in text) < 12
                or "\x00" in text
                or "\ufffd" in text
            ):
                raise ValueError(f"Unreadable text on page {number}")
            pages.append((number, text))
        return pages
    except (PyPdfError, IndexError, KeyError, TypeError, UnicodeError) as exc:
        raise ValueError("Unreadable PDF") from exc
