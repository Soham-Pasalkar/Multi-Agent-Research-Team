import os
from pathlib import Path

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

def load_prompt_template(template_name: str) -> str:
    """
    Loads a prompt template from the prompts/ directory.
    If the file cannot be read, returns a fallback default.
    """
    prompt_file = PROMPTS_DIR / f"{template_name}.txt"
    if prompt_file.exists():
        with open(prompt_file, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content:
                return content
    raise FileNotFoundError(f"Prompt template '{template_name}' not found at {prompt_file}")
