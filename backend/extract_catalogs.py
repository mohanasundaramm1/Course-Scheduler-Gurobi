import os
from pypdf import PdfReader

CATALOG_DIR = "catalogs"

def extract_text(filename):
    path = os.path.join(CATALOG_DIR, filename)
    print(f"Reading {path}...")
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

if __name__ == "__main__":
    files = [f for f in os.listdir(CATALOG_DIR) if f.endswith(".pdf")]
    
    for filename in files:
        try:
            content = extract_text(filename)
            txt_filename = filename.replace(".pdf", ".txt")
            with open(txt_filename, "w") as f:
                f.write(content)
            print(f"Saved {txt_filename} ({len(content)} chars)")
        except Exception as e:
            print(f"Failed to read {filename}: {e}")
