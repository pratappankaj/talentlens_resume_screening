import re

DEGREES = ["PhD", "M.Tech", "B.Tech", "B.E.", "MCA", "BCA", "M.Sc", "B.Sc", "MBA", "Bachelor's", "Bachelor", "Master's", "Master"]
def extract_education(text):
    matches=[]
    for degree in DEGREES:
        if re.search(re.escape(degree), text or "", re.I): matches.append(degree)
    return list(dict.fromkeys(matches))
