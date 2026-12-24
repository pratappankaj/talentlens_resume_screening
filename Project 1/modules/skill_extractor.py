import json
import re
from pathlib import Path

SKILLS_PATH = Path(__file__).resolve().parents[1] / "data" / "skills_dictionary.json"
def load_skills():
    return json.loads(SKILLS_PATH.read_text(encoding="utf-8"))

def extract_skills(text):
    text = text or ""
    found = []
    for skill in load_skills():
        if re.search(r"(?<![\w+#.])" + re.escape(skill) + r"(?![\w+#.])", text, re.I):
            found.append(skill)
    return found
