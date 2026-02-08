# Autonomous Insurance Claims Processing Agent

## Problem
Automate extraction and routing of FNOL insurance claims.

## Approach
- Extract text from FNOL PDF using pdfplumber
- Parse key fields using regex
- Validate mandatory fields
- Apply rule-based routing
- Output structured JSON response

## Routing Rules
- Missing fields → Manual Review
- Keywords like fraud → Investigation Flag
- Injury claims → Specialist Queue
- Damage < 25,000 → Fast-track

## How to Run
```bash
pip install -r requirements.txt
python main.py
