from pypdf import PdfReader


def extract_text(file_path):
    pages = []

    reader = PdfReader(file_path)

    for index, page in enumerate(reader.pages):
        text = page.extract_text() or ""

        pages.append({
            "page_number": index + 1,
            "text": text
        })

    return pages