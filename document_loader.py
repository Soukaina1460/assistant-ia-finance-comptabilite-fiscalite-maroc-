from pathlib import Path
import fitz

def extract_pdf_pages(folder):
    """Extrait le texte page par page et conserve les métadonnées de provenance."""
    records = []
    for path in Path(folder).rglob("*.pdf"):
        category = path.parent.name.lower()
        try:
            doc = fitz.open(path)
            for page_no, page in enumerate(doc, start=1):
                text = page.get_text("text").strip()
                if text:
                    records.append({
                        "filename": path.name,
                        "category": category,
                        "page": page_no,
                        "content": text
                    })
        except Exception as exc:
            print(f"PDF ignoré ({path.name}) : {exc}")
    return records
