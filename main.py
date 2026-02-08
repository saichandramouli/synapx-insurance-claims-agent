import pdfplumber
import re
import json

MANDATORY_FIELDS = [
    "policy_number",
    "policyholder_name",
    "date",
    "time",
    "location",
    "description",
    "claim_type",
    "estimated_damage"
]

def extract_text(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text.lower()

def extract_fields(text):
    fields = {}

    patterns = {
        "policy_number": r"policy number[:\s]*([a-z0-9\-]+)",
        "policyholder_name": r"name of insured[:\s]*([a-z\s]+)",
        "date": r"date of loss[:\s]*([0-9\/]+)",
        "time": r"time[:\s]*([0-9:apm\s]+)",
        "location": r"location of loss[:\s]*([a-z0-9,\s]+)",
        "description": r"description of accident[:\s]*([\s\S]+?)insured vehicle",
        "claim_type": r"claim type[:\s]*([a-z]+)",
        "estimated_damage": r"estimate amount[:\s]*([\d,]+)"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            value = match.group(1).strip()
            if key == "estimated_damage":
                value = int(value.replace(",", ""))
            fields[key] = value

    return fields

def route_claim(fields):
    missing = [f for f in MANDATORY_FIELDS if f not in fields]

    if missing:
        return "Manual Review", "Mandatory fields missing"

    if any(word in fields["description"] for word in ["fraud", "staged", "inconsistent"]):
        return "Investigation Flag", "Suspicious keywords detected"

    if fields["claim_type"] == "injury":
        return "Specialist Queue", "Injury-related claim"

    if fields["estimated_damage"] < 25000:
        return "Fast-track", "Low estimated damage"

    return "Manual Review", "Default routing"

def process_claim(pdf_path):
    text = extract_text(pdf_path)
    extracted = extract_fields(text)
    route, reason = route_claim(extracted)

    return {
        "extractedFields": extracted,
        "missingFields": [f for f in MANDATORY_FIELDS if f not in extracted],
        "recommendedRoute": route,
        "reasoning": reason
    }

if __name__ == "__main__":
    result = process_claim("sample_fnol.pdf")
    print(json.dumps(result, indent=2))
