import re


def clean_text(text: str) -> str:
    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove null bytes, form feeds, unicode replacement chars
    text = re.sub(r"[\x00\x0c�]", "", text)

    # Collapse horizontal whitespace (spaces/tabs) to single space
    text = re.sub(r"[ \t]+", " ", text)

    # Remove trailing/leading spaces on each line
    text = re.sub(r" +\n", "\n", text)
    text = re.sub(r"\n +", "\n", text)

    # Remove common legal PDF page markers:
    # "- 12 -", "— 12 —", "Página 12", "Pág. 12", "Page 12"
    text = re.sub(r"^\s*[-—]\s*\d+\s*[-—]\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[Pp]á?g(?:ina|\.?)\.?\s*\d+\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[Pp]age\s*\d+\s*$", "", text, flags=re.MULTILINE)

    # Salta-specific boilerplate
    text = re.sub(r"Boletín Oficial de Salta", "", text)
    text = re.sub(r"\d+\s+de\s+\d+", "", text)          # pagination "1 de 85"
    text = re.sub(r"https?://[^\s]+", "", text)           # URLs
    text = re.sub(r"\d{1,2}/\d{1,2}/\d{4}\s\d{2}:\d{2}", "", text)  # "2/2/2026 08:40"

    # Collapse 3+ blank lines to max 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()
