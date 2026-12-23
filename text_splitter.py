import re


def split_text(text, chunk_size=800, chunk_overlap=150):
    """Split one string into overlapping chunks, preferring sentence/word breaks."""
    text = re.sub(r"\s+", " ", text).strip()
    length = len(text)
    chunks = []
    start = 0

    while start < length:
        end = min(start + chunk_size, length)

        if end < length:
            # Look for a natural break in the last 40% of the chunk
            window_start = start + int(chunk_size * 0.6)
            cut = text.rfind(". ", window_start, end)
            if cut != -1:
                end = cut + 1
            else:
                space = text.rfind(" ", window_start, end)
                if space != -1:
                    end = space

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)

        if end >= length:
            break
        start = max(end - chunk_overlap, start + 1)

    return chunks


def split_documents(documents, chunk_size=800, chunk_overlap=150):
    """Turn page records into chunk records, keeping source and page info."""
    chunks = []
    for doc in documents:
        for piece in split_text(doc["text"], chunk_size, chunk_overlap):
            chunks.append(
                {"text": piece, "source": doc["source"], "page": doc["page"]}
            )
    return chunks