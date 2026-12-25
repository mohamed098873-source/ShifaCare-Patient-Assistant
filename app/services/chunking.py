
def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    if size <= 0:
        raise ValueError("size must be greater than zero")

    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be between 0 and size")

    text = text.strip()

    if not text:
        return []

    # Split text by Markdown sections
    sections = []
    current_section = []

    for line in text.splitlines():
        if line.startswith("#") and current_section:
            sections.append("\n".join(current_section).strip())
            current_section = []

        current_section.append(line)

    if current_section:
        sections.append("\n".join(current_section).strip())

    chunks = []

    for section in sections:
        if len(section) <= size:
            chunks.append(section)
            continue

        # Split large sections into smaller pieces
        start = 0

        while start < len(section):
            end = min(start + size, len(section))

            if end < len(section):
                position = section.rfind("\n", start, end)

                if position > start:
                    end = position

            piece = section[start:end].strip()

            if piece:
                chunks.append(piece)

            if end >= len(section):
                break

            start = max(end - overlap, start + 1)

    return chunks
