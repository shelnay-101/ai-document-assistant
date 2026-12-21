from app.chunker import chunk_text


def test_chunking():
    pages = [
        {
            "page_number": 1,
            "text": "abcdefghij"
        }
    ]

    chunks = chunk_text(
        pages,
        chunk_size=5,
        overlap=2
    )

    assert len(chunks) == 3
    assert chunks[0]["text"] == "abcde"
    assert chunks[1]["text"] == "defgh"
    assert chunks[2]["text"] == "ghij"


def test_empty_page():
    pages = [
        {
            "page_number": 1,
            "text": ""
        }
    ]

    assert chunk_text(pages) == []