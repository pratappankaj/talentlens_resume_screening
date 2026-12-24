import re
from datetime import date

def required_years(text):
    m=re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years?", text or "", re.I)
    return float(m.group(1)) if m else None

def estimate_experience(text):
    """Estimate duration from explicit year ranges; overlaps are not double counted."""
    current=date.today().year; spans=[]
    for m in re.finditer(r"\b(19\d{2}|20\d{2})\s*[-–to]+\s*(present|current|\d{4})\b", text or "", re.I):
        start=int(m.group(1)); end=current if m.group(2).lower() in ("present","current") else int(m.group(2))
        if 1970 <= start <= end <= current+1: spans.append((start,end))
    if not spans: return None
    spans.sort(); total=0; a,b=spans[0]
    for x,y in spans[1:]:
        if x<=b: b=max(b,y)
        else: total+=b-a; a,b=x,y
    return round(total+b-a,1)
