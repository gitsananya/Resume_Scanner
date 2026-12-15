import pymupdf


def extract_pdf_links(pdf_path: str) -> list[dict]:
    extracted_links = []

    try:
        with pymupdf.open(pdf_path) as doc:

            if not doc.is_pdf:
                raise ValueError("The provided file is not a PDF.")

            if doc.needs_pass:
                raise ValueError("The PDF is password protected.")

            for page_num, page in enumerate(doc, start=1):
                for link in page.get_links():

                    uri = link.get("uri")

                    if not uri:
                        continue

                    rect = link.get("from")
                    anchor_text = (
                        page.get_textbox(rect).strip()
                        if rect else ""
                    )

                    extracted_links.append({
                        "page": page_num,
                        "text": " ".join(anchor_text.split()),
                        "url": uri
                    })

    except pymupdf.FileNotFoundError as e:
        raise ValueError("PDF file not found.") from e

    except pymupdf.EmptyFileError as e:
        raise ValueError("The PDF file is empty.") from e

    except pymupdf.FileDataError as e:
        raise ValueError("Invalid or corrupted PDF file.") from e

    return extracted_links


if __name__ == "__main__":
    links = extract_pdf_links("sample.pdf")

    for item in links:
        print(item)