import os
import re

def allowed_file(filename, allowed_extensions={'txt', 'pdf'}):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def clean_text(text: str) -> str:
    """Removes excessive whitespace and cleans the extracted text."""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()
