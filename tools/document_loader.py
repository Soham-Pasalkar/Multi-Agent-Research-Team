import os
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)

def load_document(file_path: str, max_chars: int = 15000) -> Dict[str, Any]:
    """
    Loads a local document (.txt, .md, .pdf, .json) and extracts its textual content.
    Caps content to max_chars to avoid blowing LLM context windows.
    """
    path = Path(file_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Document not found at {file_path}")

    suffix = path.suffix.lower()
    text = ""

    if suffix in (".txt", ".md", ".json"):
        try:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
        except UnicodeDecodeError:
            with open(path, "r", encoding="latin-1") as f:
                text = f.read()

    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            pages_text = []
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                pages_text.append(f"--- Page {i + 1} ---\n{page_text}")
            text = "\n\n".join(pages_text)
        except Exception as e:
            logger.error(f"Error parsing PDF '{file_path}': {e}")
            raise ValueError(f"Failed to read PDF file '{path.name}': {e}")
    else:
        raise ValueError(f"Unsupported file format '{suffix}'. Supported: .txt, .md, .pdf, .json")

    is_truncated = False
    original_len = len(text)
    if len(text) > max_chars:
        text = text[:max_chars] + f"\n\n[... Truncated {original_len - max_chars} characters for context budget ...]"
        is_truncated = True

    return {
        "filename": path.name,
        "path": str(path),
        "extension": suffix,
        "text": text.strip(),
        "char_count": len(text),
        "is_truncated": is_truncated
    }

def format_documents_for_prompt(docs: List[Dict[str, Any]]) -> str:
    """
    Formats a list of loaded documents into a readable markdown section for agent prompts.
    """
    if not docs:
        return "No local documents provided."

    formatted = []
    for doc in docs:
        fname = doc.get("filename", "Document")
        body = doc.get("text", "")
        formatted.append(f"### [Local Document: {fname}]\n{body}")

    return "\n\n".join(formatted)
