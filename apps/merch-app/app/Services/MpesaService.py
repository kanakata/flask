from __future__ import annotations

import base64
import csv
import json
import os
import pathlib
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import requests
from requests.auth import HTTPBasicAuth

from app.Model.MpesaModel import MpesaPaymentModel
from app.Model.OrderModel import OrderModel
from app.Model.ProductModel import product_db

BASE_DIR = pathlib.Path(__file__).resolve().parents[2]
LOG_LOCK = threading.Lock()
TOKEN_LOCK = threading.Lock()

REQUIRED_ENV_VARS = (
    "PASSKEY",
    "CONSUMER_KEY",
    "CONSUMER_SECRET",
    "SHORTCODE",
    "CALLBACK_URL",
    "STK_PUSH_URL",
)

INIT_FIELDS = [
    "recorded_at",
    "status",
    "merchant_request_id",
    "checkout_request_id",
    "account_reference",
    "amount",
    "phone",
    "payload_json",
]

SUCCESS_FIELDS = [
    "recorded_at",
    "status",
    "merchant_request_id",
    "checkout_request_id",
    "account_reference",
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
    "account_reference",
    "result_code",
    "result_desc",
    "payload_json",
]


@dataclass(frozen=True)
class MpesaConfig:
    passkey: str
    consumer_key: str
    consumer_secret: str
    shortcode: str
    callback_url: str
    stk_push_url: str
    access_token_url: str = (
        "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    )
    transaction_type: str = "CustomerPayBillOnline"
    description_prefix: str = "Order"
    timeout: int = 15
    logs_dir: pathlib.Path = BASE_DIR / "logs"

    @classmethod
    def from_env(cls, logs_dir: pathlib.Path | None = None, timeout: int = 15) -> MpesaConfig:
        missing = [name for name in REQUIRED_ENV_VARS if not os.getenv(name)]
        if missing:
            raise ValueError(f"Missing required env vars: {', '.join(missing)}")

        return cls(
            passkey=os.environ["PASSKEY"],
            consumer_key=os.environ["CONSUMER_KEY"],
            consumer_secret=os.environ["CONSUMER_SECRET"],
            shortcode=os.environ["SHORTCODE"],
            callback_url=os.environ["CALLBACK_URL"],
            stk_push_url=os.environ["STK_PUSH_URL"],
            access_token_url=os.getenv("ACCESS_TOKEN_URL", cls.access_token_url),
            transaction_type=os.getenv("MPESA_TRANSACTION_TYPE", cls.transaction_type),
            description_prefix=os.getenv("MPESA_DESC_PREFIX", cls.description_prefix),
            timeout=timeout,
            logs_dir=logs_dir or (BASE_DIR / "logs"),
        )


def normalize_msisdn(phone: str) -> str:
    digits = "".join(ch for ch in (phone or "") if ch.isdigit())
    if digits.startswith("0") and len(digits) == 10:
        return "254" + digits[1:]
    if digits.startswith("254") and len(digits) == 12:
        return digits
    if len(digits) == 9 and digits[0] in ("7", "1"):
        return "254" + digits
    return digits


def append_csv_row(path: pathlib.Path, fieldnames: list[str], row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with LOG_LOCK:
        write_header = not path.exists() or path.stat().st_size == 0
        with path.open("a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                writer.writeheader()
            writer.writerow(row)


class MpesaService:
    def __init__(self, config: MpesaConfig | None = None, timeout: int = 15, logs_dir: pathlib.Path | None = None):
        self.config = config or MpesaConfig.from_env(logs_dir=logs_dir, timeout=timeout)
        self._cached_token: str | None = None
        self._token_expires_at: float = 0.0

    def access_token(self, force_refresh: bool = False) -> str:
        now = time.monotonic()
        with TOKEN_LOCK:
            if not force_refresh and self._cached_token and now < self._token_expires_at:
                return self._cached_token

            response = requests.get(
                url=self.config.access_token_url,
                auth=HTTPBasicAuth(self.config.consumer_key, self.config.consumer_secret),
                timeout=self.config.timeout,
            )
            response.raise_for_status()
            data = response.json()
            token = data.get("access_token")
            if not token:
                raise ValueError("M-Pesa OAuth response missing access_token.")

            expires_in = int(data.get("expires_in", 3599))
            self._cached_token = token
            self._token_expires_at = now + max(30, expires_in - 60)
            return token

    def stk_push(self, phone: str, amount: int | float, account_reference: str) -> dict[str, Any]:
        ref = str(account_reference).strip()
        if not ref or len(ref) > 12:
            raise ValueError("Account reference must be between 1 and 12 characters.")

        msisdn = normalize_msisdn(phone)
        if len(msisdn) != 12:
            raise ValueError("Phone number must be a valid Kenyan mobile number.")

        stk_amount = max(1, int(round(float(amount))))
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        password = base64.b64encode(
            f"{self.config.shortcode}{self.config.passkey}{timestamp}".encode("utf-8")
        ).decode("utf-8")

        payload = {
            "BusinessShortCode": self.config.shortcode,
            "Password": password,
            "Timestamp": timestamp,
            "TransactionType": self.config.transaction_type,
            "Amount": stk_amount,
            "PartyA": msisdn,
            "PartyB": self.config.shortcode,
            "PhoneNumber": msisdn,
            "CallBackURL": self.config.callback_url,
            "AccountReference": ref,
            "TransactionDesc": f"{self.config.description_prefix} {ref}",
        }

        token = self.access_token()
        response = requests.post(
            url=self.config.stk_push_url,
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json=payload,
            timeout=self.config.timeout,
        )
        if response.status_code == 401:
            token = self.access_token(force_refresh=True)
            response = requests.post(
                url=self.config.stk_push_url,
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
                json=payload,
                timeout=self.config.timeout,
            )
        response.raise_for_status()
        return response.json()

    def record_initiation(
        self,
        phone: str,
        amount: int | float,
        account_reference: str,
        stk_response: dict[str, Any],
        order: OrderModel | None = None,
    ) -> MpesaPaymentModel:
        msisdn = normalize_msisdn(phone)
        ref = str(account_reference).strip()
        merchant_req_id = stk_response.get("MerchantRequestID")
        checkout_req_id = stk_response.get("CheckoutRequestID")
        accepted = stk_response.get("ResponseCode") == "0"
        status = "PENDING" if accepted else "INIT_FAILED"
        recorded_at = datetime.now(timezone.utc).isoformat()
        payload_json = json.dumps(stk_response)
        result_desc = stk_response.get("ResponseDescription") or stk_response.get("errorMessage")

        try:
            payment = (
                MpesaPaymentModel.query.filter_by(checkout_request_id=checkout_req_id).first()
                if checkout_req_id
                else None
            )
            if payment is None:
                payment = MpesaPaymentModel(
                    order_id=order.id if order else None,
                    account_reference=ref,
                    merchant_request_id=merchant_req_id,
                    checkout_request_id=checkout_req_id,
                    phone=msisdn,
                    amount=float(amount),
                    status=status,
                    result_desc=result_desc,
                    payload_json=payload_json,
                )
                product_db.session.add(payment)
            else:
                payment.status = status
                payment.result_desc = result_desc
                payment.payload_json = payload_json

            if order and checkout_req_id and not order.payment_reference:
                order.payment_reference = checkout_req_id

            product_db.session.commit()
        except Exception:
            product_db.session.rollback()
            raise

        append_csv_row(
            self.config.logs_dir / "initiated_mpesa_payments.csv",
            INIT_FIELDS,
            {
                "recorded_at": recorded_at,
                "status": status,
                "merchant_request_id": merchant_req_id,
                "checkout_request_id": checkout_req_id,
                "account_reference": ref,
                "amount": amount,
                "phone": msisdn,
                "payload_json": payload_json,
            },
        )
        return payment

    def record_callback(self, payload: dict[str, Any]) -> dict[str, Any]:
        stk = (payload or {}).get("Body", {}).get("stkCallback", {})
        merchant_req_id = stk.get("MerchantRequestID")
        checkout_req_id = stk.get("CheckoutRequestID")
        result_code = stk.get("ResultCode")
        result_desc = stk.get("ResultDesc")
        recorded_at = datetime.now(timezone.utc).isoformat()
        payload_json = json.dumps(payload)

        payment = (
            MpesaPaymentModel.query.filter_by(checkout_request_id=checkout_req_id).first()
            if checkout_req_id
            else None
        )
        order = payment.order if payment and payment.order else None
        if order is None and checkout_req_id:
            order = OrderModel.query.filter_by(payment_reference=checkout_req_id).first()

        account_reference = (
            order.order_number if order else (payment.account_reference if payment else None)
        )

        # Idempotency guard for duplicate callbacks
        if payment and payment.status == "PAID" and result_code == 0:
            return {
                "status": "PAID",
                "receipt": payment.receipt,
                "reason": None,
                "order_number": account_reference,
                "duplicate": True,
            }

        try:
            if result_code == 0:
                items = stk.get("CallbackMetadata", {}).get("Item", [])
                metadata = {item["Name"]: item.get("Value") for item in items if "Name" in item}
                receipt = metadata.get("MpesaReceiptNumber")
                amount = metadata.get("Amount")
                phone = normalize_msisdn(str(metadata.get("PhoneNumber") or ""))
                tx_date = str(metadata.get("TransactionDate") or "")

                if payment:
                    payment.status = "PAID"
                    payment.receipt = receipt
                    payment.result_code = result_code
                    payment.result_desc = result_desc
                    payment.tx_date = tx_date
                    payment.payload_json = payload_json
                    if amount is not None:
                        payment.amount = float(amount)
                    if phone:
                        payment.phone = phone

                if order:
                    order.status = "Paid"
                    if receipt:
                        order.payment_reference = str(receipt)

                product_db.session.commit()

                append_csv_row(
                    self.config.logs_dir / "success_mpesa_callbacks.csv",
                    SUCCESS_FIELDS,
                    {
                        "recorded_at": recorded_at,
                        "status": "PAID",
                        "merchant_request_id": merchant_req_id,
                        "checkout_request_id": checkout_req_id,
                        "account_reference": account_reference,
                        "amount": amount,
                        "receipt": receipt,
                        "phone": phone,
                        "tx_date": tx_date,
                        "payload_json": payload_json,
                    },
                )
                return {
                    "status": "PAID",
                    "receipt": receipt,
                    "reason": None,
                    "order_number": account_reference,
                }

            if payment:
                payment.status = "FAILED"
                payment.result_code = result_code
                payment.result_desc = result_desc
                payment.payload_json = payload_json

            if order and order.status != "Paid":
                order.status = "Payment Failed"

            product_db.session.commit()

            append_csv_row(
                self.config.logs_dir / "failed_mpesa_callbacks.csv",
                FAILED_FIELDS,
                {
                    "recorded_at": recorded_at,
                    "status": "FAILED",
                    "merchant_request_id": merchant_req_id,
                    "checkout_request_id": checkout_req_id,
                    "account_reference": account_reference,
                    "result_code": result_code,
                    "result_desc": result_desc,
                    "payload_json": payload_json,
                },
            )
            return {
                "status": "FAILED",
                "receipt": None,
                "reason": result_desc,
                "order_number": account_reference,
            }
        except Exception:
            product_db.session.rollback()
            raise

    def pay(
        self,
        phone_number: str,
        amount: int | float,
        account_reference: str,
        order: OrderModel | None = None,
    ) -> dict[str, Any]:
        stk_response = self.stk_push(
            phone=phone_number,
            amount=amount,
            account_reference=account_reference,
        )
        self.record_initiation(
            phone=phone_number,
            amount=amount,
            account_reference=account_reference,
            stk_response=stk_response,
            order=order,
        )
        accepted = isinstance(stk_response, dict) and stk_response.get("ResponseCode") == "0"
        return {"status": 1 if accepted else 0, "res": stk_response}