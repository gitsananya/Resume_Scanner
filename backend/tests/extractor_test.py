import pytest
import pymupdf

from scanner.extractor import extract_pdf_links


def create_pdf(path, pages):
    with pymupdf.open() as doc:
        for urls in pages:
            page = doc.new_page()

            for i, url in enumerate(urls):
                y = 50 + i * 30

                page.insert_text((50, y), url)

                page.insert_link({
                    "kind": pymupdf.LINK_URI,
                    "from": pymupdf.Rect(
                        45, y - 15, 550, y + 5
                    ),
                    "uri": url
                })

        doc.save(str(path))

def test_multi_page_pdf(tmp_path):
    path = tmp_path / "multi_page.pdf"

    create_pdf(path, [
        ["https://github.com"],
        ["https://leetcode.com"]
    ])

    links = extract_pdf_links(str(path))

    assert len(links) == 2

    assert links[0]["page"] == 1
    assert links[0]["url"] == "https://github.com"

    assert links[1]["page"] == 2
    assert links[1]["url"] == "https://leetcode.com"


def test_pdf_without_links(tmp_path):
    path = tmp_path / "no_links.pdf"

    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text(
            (50, 50),
            "https://github.com"
        )
        doc.save(str(path))

    links = extract_pdf_links(str(path))

    assert links == []


def test_invalid_pdf(tmp_path):
    path = tmp_path / "invalid.pdf"

    path.write_text("This is not a valid PDF.")

    with pytest.raises(ValueError):
        extract_pdf_links(str(path))


def test_missing_pdf(tmp_path):
    path = tmp_path / "missing.pdf"

    with pytest.raises(ValueError):
        extract_pdf_links(str(path))


def test_empty_pdf(tmp_path):
    path = tmp_path / "empty.pdf"
    path.touch()

    with pytest.raises(ValueError):
        extract_pdf_links(str(path))


def test_duplicate_urls(tmp_path):
    path = tmp_path / "duplicates.pdf"

    create_pdf(path, [
        ["https://github.com"],
        ["https://github.com"]
    ])

    links = extract_pdf_links(str(path))

    assert len(links) == 2

    assert links[0]["url"] == links[1]["url"]

    assert links[0]["page"] == 1
    assert links[1]["page"] == 2