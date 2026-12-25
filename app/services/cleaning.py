import re
import unicodedata


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)

    text = text.replace("\r\n", "\n")
    text = text.replace("\t", " ")
    text = text.replace("\u00a0", " ")

    lines = [
        re.sub(r" {2,}", " ", line).strip()
        for line in text.split("\n")
    ]

    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()