import re

def clean_text(text):
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def chunk_records(records, chunk_size=1000, overlap=150):
    """Découpe chaque page en passages avec chevauchement et provenance conservée."""
    chunks = []
    for rec in records:
        content = clean_text(rec["content"])
        start = 0
        while start < len(content):
            end = min(start + chunk_size, len(content))
            part = content[start:end].strip()
            if part:
                chunks.append({
                    **{k: rec[k] for k in ("filename", "category", "page")},
                    "chunk_id": len(chunks),
                    "content": part
                })
            if end >= len(content):
                break
            start = max(0, end - overlap)
    return chunks
