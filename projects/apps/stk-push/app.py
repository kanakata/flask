import base64
import json
import os
import pathlib
from datetime import datetime
import csv
import json
import threading
import requests
from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from requests.auth import HTTPBasicAuth

load_dotenv()

BASE_DIR = pathlib.Path(__file__).resolve().parent
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", b'_5#y2L"F4Q8z\n\xec]/')

PAYMENT_STATES: dict[str, dict] = {}  # swap for SQLite/Redis in production

REQUIRED_ENV_VARS = (
    "PASSKEY",
    "CONSUMER_KEY",
    "CONSUMER_SECRET",
    "SHORTCODE",
    "CALLBACK_URL",
    "STK_PUSH_URL",
)

LOG_LOCK = threading.Lock()

SUCCESS_FIELDS = [
    "recorded_at",
    "status",
    "merchant_request_id",
    "checkout_request_id",
    "amount",
    "receipt",
    "phone",
    "tx_date",
    "payload_json",
]

FAILED_FIELDS = [
    "recorded_at",
    "status",
    "merchant_request_id",
    "checkout_request_id",
    "result_code",
    "result_desc",
    "payload_json",
]

class Mpesa:
    def __init__(self, timeout: int = 15):
        self.PASSKEY = os.getenv("PASSKEY")
        self.CONSUMER_KEY = os.getenv("CONSUMER_KEY")
        self.CONSUMER_SECRET = os.getenv("CONSUMER_SECRET")
        self.SHORTCODE = os.getenv("SHORTCODE")
        self.CALLBACK_URL = os.getenv("CALLBACK_URL")
        self.STK_PUSH_URL = os.getenv("STK_PUSH_URL")
        self.ACCESS_TOKEN_URL = os.getenv(
            "ACCESS_TOKEN_URL",
            "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials",
        )
        self.timeout = timeout

        missing = [name for name in REQUIRED_ENV_VARS if not getattr(self, name)]
        if missing:
            raise ValueError(f"Missing required env vars: {', '.join(missing)}")

    def pay(
        self, phone_number: str, amount: int, account_reference: int | str
    ) -> dict:
        stk_response = self.stkPush(
            phone=phone_number,
            amount=amount,
            account_reference=account_reference,
        )
        if isinstance(stk_response, dict) and stk_response.get("ResponseCode") == "0":
            return {"status": 1, "res": stk_response}
        return {"status": 0, "res": stk_response}

    def stkPush(
        self, phone: str, amount: int, account_reference: int | str
    ) -> dict | str:
        ref = str(account_reference).strip()
        if not ref or len(ref) > 12:
            return "Account reference must be between 1 and 12 characters."

        access_token = self.accessToken()
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(
            f"{self.SHORTCODE}{self.PASSKEY}{timestamp}".encode("utf-8")
        ).decode("utf-8")

        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }
        payload = {
            "BusinessShortCode": self.SHORTCODE,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBillOnline",
            "Amount": int(amount),
            "PartyA": phone,
            "PartyB": self.SHORTCODE,
            "PhoneNumber": phone,
            "CallBackURL": self.CALLBACK_URL,
            "AccountReference": ref,
            "TransactionDesc": f"Payment for goods worth {amount} by {phone}.",
        }

        response = requests.post(
            url=self.STK_PUSH_URL,
            headers=headers,
            json=payload,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def accessToken(self) -> str:
        response = requests.get(
            url=self.ACCESS_TOKEN_URL,
            auth=HTTPBasicAuth(self.CONSUMER_KEY, self.CONSUMER_SECRET),
            timeout=self.timeout,
        )
        response.raise_for_status()
        token = response.json().get("access_token")
        if not token:
            raise ValueError("M-Pesa OAuth response missing access_token.")
        return token

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/api/status/<checkout_request_id>")
def payment_status(checkout_request_id):
    state = PAYMENT_STATES.get(
        checkout_request_id,
        {"status": "PENDING", "receipt": None, "reason": None},
    )
    return jsonify(state)

@app.post("/api/stk-push")
def pay():
    phone = request.form.get("phone_number", "").strip()
    ref = request.form.get("account_reference", "").strip()
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    try:
        amount = int(request.form.get("amount", ""))
        if amount < 1:
            raise ValueError("Amount must be at least 1.")
    except ValueError as exc:
        msg = f"Invalid amount: {exc}"
        return jsonify({"error": msg}), 400 if is_ajax else (flash(msg), redirect(url_for("index")))[1]

    try:
        mpesa = Mpesa()
        result = mpesa.pay(phone_number=phone, amount=amount, account_reference=ref)
    except Exception as exc:
        msg = f"STK Push failed: {exc}"
        if is_ajax:
            return jsonify({"error": msg}), 502
        flash(msg)
        return render_template("index.html"), 502

    if result["status"] == 1:
        res = result["res"]
        checkout_id = res.get("CheckoutRequestID")
        if checkout_id:
            PAYMENT_STATES[checkout_id] = {
                "status": "PENDING",
                "receipt": None,
                "reason": None,
            }
        if is_ajax:
            return jsonify(res)
        return render_template("index.html", checkout_id=checkout_id)

    err_detail = result["res"]
    msg = (
        err_detail.get("errorMessage") or err_detail.get("ResponseDescription") or str(err_detail)
        if isinstance(err_detail, dict)
        else str(err_detail)
    )
    if is_ajax:
        return jsonify({"error": msg, "details": err_detail}), 400
    flash(f"Could not initiate STK Push: {msg}")
    return render_template("index.html"), 400

def _append_csv_row(path: pathlib.Path, fieldnames: list[str], row: dict) -> None:
    with LOG_LOCK:
        write_header = not path.exists() or path.stat().st_size == 0
        with path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            writer.writerow(row)


@app.post("/mpesa/callback")
def callback():
    payload = request.get_json(silent=True) or {}
    stk = payload.get("Body", {}).get("stkCallback", {})

    logs_dir = BASE_DIR / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    success_log_file = logs_dir / "success_mpesa_callbacks.csv"
    failed_log_file = logs_dir / "failed_mpesa_callbacks.csv"

    merchant_request_id = stk.get("MerchantRequestID")
    checkout_request_id = stk.get("CheckoutRequestID")
    result_code = stk.get("ResultCode")
    result_desc = stk.get("ResultDesc")
    recorded_at = datetime.now().isoformat()
    payload_json = json.dumps(payload)

    if result_code == 0:
        items = stk.get("CallbackMetadata", {}).get("Item", [])
        metadata = {
            item["Name"]: item.get("Value")
            for item in items
            if "Name" in item
        }
        receipt = metadata.get("MpesaReceiptNumber")
        row = {
            "recorded_at": recorded_at,
            "status": "PAID",
            "merchant_request_id": merchant_request_id,
            "checkout_request_id": checkout_request_id,
            "amount": metadata.get("Amount"),
            "receipt": receipt,
            "phone": metadata.get("PhoneNumber"),
            "tx_date": metadata.get("TransactionDate"),
            "payload_json": payload_json,
        }
        if checkout_request_id:
            PAYMENT_STATES[checkout_request_id] = {
                "status": "PAID",
                "receipt": receipt,
                "reason": None,
            }
        _append_csv_row(success_log_file, SUCCESS_FIELDS, row)
    else:
        row = {
            "recorded_at": recorded_at,
            "status": "FAILED",
            "merchant_request_id": merchant_request_id,
            "checkout_request_id": checkout_request_id,
            "result_code": result_code,
            "result_desc": result_desc,
            "payload_json": payload_json,
        }
        if checkout_request_id:
            PAYMENT_STATES[checkout_request_id] = {
                "status": "FAILED",
                "receipt": None,
                "reason": result_desc,
            }
        _append_csv_row(failed_log_file, FAILED_FIELDS, row)

    return jsonify({"ResultCode": 0, "ResultDesc": "Accepted"}), 200

if __name__ == "__main__":
    app.run(debug=True)