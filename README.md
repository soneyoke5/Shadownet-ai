# ShadowNet AI – Security Checker

A beginner-friendly local web app with:
- URL checks for common suspicious patterns.
- SMS/message checks for common scam wording.
- A 0–100 indicator score, risk label, and reasons.
- Dark responsive interface.

## Requirements
- Python 3.10 or newer
- Internet connection only for the first Flask installation

## Run on Windows (PowerShell)

1. Extract this ZIP.
2. Open the extracted `ShadowNet_Security_Checker` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Run these commands one by one:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py app.py
```

5. Open this address in your browser:

`http://127.0.0.1:5000`

If PowerShell blocks activation, run this once in the terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

If `py` is not recognized, use `python` instead of `py`.

## Important limitations
This is an educational demo using a local TF-IDF and logistic-regression text classifier together with transparent rule-based checks. It is not a live threat-intelligence service. It does not visit URLs, follow redirects, check domain registration, or save submitted messages. Scores are indicators only; a low score does not prove something is safe. Do not paste private or confidential messages into any scanner you do not control.

## Project structure

```text
ShadowNet_Security_Checker/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── app.js
    └── style.css
```
