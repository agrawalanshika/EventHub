def split(pages, size=80, overlap=16):
    if not 0 <= overlap < size:
        raise ValueError("Invalid chunk overlap")
    for page, text in pages:
        words = text.split()
        for start in range(0, len(words), size - overlap):
            yield page, " ".join(words[start : start + size])
            if start + size >= len(words):
                break
