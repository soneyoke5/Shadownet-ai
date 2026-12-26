from flask import Flask, render_template, request, jsonify
from urllib.parse import urlparse
import ipaddress
import re
from ai_detector import predict_risk
import os

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly",
    "is.gd", "buff.ly", "cutt.ly", "rb.gy"
}
SUSPICIOUS_WORDS = {
    "verify", "login", "secure", "update", "bank", "account",
    "wallet", "claim", "free", "bonus", "gift", "password"
}
SCAM_PHRASES = [
    "account will be blocked", "account suspended", "verify your account",
    "claim your prize", "you have won", "urgent action", "limited time",
    "click the link", "payment failed", "kyc update", "refund pending",
    "delivery failed", "your parcel is on hold"
]

def score_result(score, findings):
    score = max(0, min(100, round(score)))

    if score >= 60:
        level = "High risk"
        status = "SUSPICIOUS"
    elif score >= 30:
        level = "Needs caution"
        status = "WARNING"
    else:
        level = "Lower risk signals"
        status = "LIKELY SAFE"

    return {
        "score": score,
        "level": level,
        "status": status,
        "findings": findings
    }


def add_ai_score(message, result):
    rule_score = result["score"]
    ai_score = predict_risk(message)

    combined_score = (
        rule_score * 0.35 +
        ai_score * 0.65
    )

    updated = score_result(combined_score, result["findings"])

    updated["ai_score"] = ai_score
    updated["rule_score"] = rule_score

    updated["findings"].append(
        "A local machine-learning model also evaluated this input."
    )

    return updated

def scan_url(raw_url):
    findings = []
    score = 0
    value = raw_url.strip()

    if not value:
        return score_result(0, ["Enter a URL to scan."])

    candidate = value if "://" in value else "https://" + value
    try:
        parsed = urlparse(candidate)
        host = (parsed.hostname or "").lower().rstrip(".")
        if not host or "." not in host:
            return score_result(50, ["The address does not look like a complete domain name."])
    except Exception:
        return score_result(50, ["The URL could not be parsed."])

    if parsed.scheme.lower() != "https":
        score += 15
        findings.append("The address does not use HTTPS.")
    if "@" in value:
        score += 25
        findings.append("The URL contains an @ symbol, which can disguise the actual destination.")
    if re.match(r"^\d{1,3}(?:\.\d{1,3}){3}$", host):
        try:
            ipaddress.ip_address(host)
            score += 25
            findings.append("The link uses a raw IP address instead of a normal domain.")
        except ValueError:
            pass
    if host in SHORTENERS:
        score += 20
        findings.append("This is a URL-shortening domain, so the final destination is hidden.")
    if host.startswith("xn--") or ".xn--" in host:
        score += 20
        findings.append("The domain uses internationalized/punycode characters; check for look-alike spelling.")
    labels = host.split(".")
    if len(labels) >= 5:
        score += 10
        findings.append("The domain has an unusually large number of subdomains.")
    if any(word in value.lower() for word in SUSPICIOUS_WORDS):
        score += 10
        findings.append("The URL contains words commonly used in account or reward lures.")
    if len(value) > 120:
        score += 10
        findings.append("The URL is unusually long.")
    if not findings:
        findings.append("No obvious warning signs were found by these basic checks.")

    findings.append("This checker does not open the link or verify the website's live reputation.")
    return score_result(score, findings)

def scan_sms(message):
    findings = []
    score = 0
    text = message.strip().lower()
    if not text:
        return score_result(0, ["Paste a message to scan."])

    checks = [
        (r"\b(otp|one[- ]time password|verification code)\b", 25,
         "The message mentions an OTP or verification code. Never share it with anyone."),
        (r"\b(password|pin|cvv|card number|login details)\b", 30,
         "The message asks for sensitive account or payment information."),
        (r"\b(urgent|immediately|within \d+ hours|today only|act now)\b", 15,
         "Urgent or pressure-based wording is present."),
        (r"\b(won|winner|prize|lottery|gift|reward|bonus)\b", 20,
         "It uses a prize, lottery, gift, or reward lure."),
        (r"\b(blocked|suspended|deactivated| KYC|kyc )\b", 20,
         "It uses an account-blocking or KYC warning."),
        (r"\b(pay|payment|transfer|fee|refund|upi)\b", 15,
         "It mentions payment, transfer, fees, refunds, or UPI."),
        (r"https?://|www\.", 15,
         "The message contains a web link. Do not open unexpected links.")
    ]
    for pattern, points, note in checks:
        if re.search(pattern, text):
            score += points
            findings.append(note)

    if re.search(r"\b(bank|police|government|courier|support team)\b", text):
        score += 10
        findings.append("The sender appears to invoke an official organization or support team; verify independently.")

    if not findings:
        findings.append("No common scam phrases were detected. This does not prove the message is genuine.")
    findings.append("Never share OTPs, PINs, passwords, or payment details. Contact the organization using its official app or website.")
    return score_result(score, findings)

@app.route("/api/scan-url", methods=["POST"])
def api_scan_url():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "")

    result = scan_url(url)

    if not url.strip():
        return jsonify(result)

    return jsonify(add_ai_score(url, result))


@app.route("/api/scan-sms", methods=["POST"])
def api_scan_sms():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")

    result = scan_sms(message)

    if not message.strip():
        return jsonify(result)

    return jsonify(add_ai_score(message, result))


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
    