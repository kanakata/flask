import base64
from datetime import datetime, timedelta
import os
import re
from typing import Any
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
import requests
from requests.auth import HTTPBasicAuth
load_dotenv()

class MpesaError(Exception):
  """Raised when an M-Pesa Daraja request or payload validation fails."""

class MpesaController:
  """Safaricom Daraja API client for OAuth tokens, STK Push, and status queries."""

  SANDBOX_BASE_URL = "https://sandbox.safaricom.co.ke"
  LIVE_BASE_URL = "https://api.safaricom.co.ke"
  EAT_TZ = ZoneInfo("Africa/Nairobi")

  def __init__(
      self,
      consumer_key: str | None = None,
      consumer_secret: str | None = None,
      business_shortcode: str | None = None,
      passkey: str | None = None,
      environment: str | None = None,
      party_b: str | None = None,
      default_callback_url: str | None = None,
      timeout: int = 15,
  ) -> None:
    env_name = (
        environment or os.getenv("MPESA_ENV", "sandbox")
    ).strip().lower()
    self.environment = "live" if env_name == "live" else "sandbox"
    self.base_url = (
        self.LIVE_BASE_URL if self.environment == "live" else self.SANDBOX_BASE_URL
    )

    self.consumer_key = (
        consumer_key or os.getenv("MPESA_CONSUMER_KEY", "")
    ).strip()
    self.consumer_secret = (
        consumer_secret or os.getenv("MPESA_CONSUMER_SECRET", "")
    ).strip()
    self.business_shortcode = (
        business_shortcode or os.getenv("MPESA_SHORTCODE", "174379")
    ).strip()
    self.passkey = (passkey or os.getenv("MPESA_PASSKEY", "")).strip()
    self.party_b = (
        party_b or os.getenv("MPESA_PARTY_B") or self.business_shortcode
    ).strip()
    self.default_callback_url = (
        default_callback_url or os.getenv("MPESA_CALLBACK_URL", "")
    ).strip()
    self.timeout = timeout

    self._access_token: str | None = None
    self._token_expires_at: datetime | None = None

  @staticmethod
  def normalize_phone(phone_number: str) -> str:
    """Normalizes Kenyan mobile numbers to 2547XXXXXXXX or 2541XXXXXXXX."""
    digits = re.sub(r"\D", "", phone_number or "")
    if digits.startswith("254") and len(digits) == 12:
      normalized = digits
    elif digits.startswith("0") and len(digits) == 10:
      normalized = "254" + digits[1:]
    elif len(digits) == 9 and digits[0] in ("7", "1"):
      normalized = "254" + digits
    else:
      raise MpesaError(
          f"Invalid Kenyan phone number '{phone_number}'. Expected 2547XXXXXXXX or 2541XXXXXXXX."
      )

    if not re.fullmatch(r"254[17]\d{8}", normalized):
      raise MpesaError(f"Unsupported M-Pesa phone number format '{phone_number}'.")
    return normalized

  def _require_credentials(self) -> None:
    if not self.consumer_key or not self.consumer_secret:
      raise MpesaError(
          "Missing MPESA_CONSUMER_KEY or MPESA_CONSUMER_SECRET."
      )

  def _require_stk_credentials(self) -> None:
    self._require_credentials()
    if not self.business_shortcode or not self.passkey:
      raise MpesaError("Missing MPESA_SHORTCODE or MPESA_PASSKEY.")

  def get_access_token(self, force_refresh: bool = False) -> str:
    """Fetches and caches the Daraja OAuth2 bearer token (valid ~1 hour)."""
    now = datetime.now(self.EAT_TZ)
    if (
        not force_refresh
        and self._access_token
        and self._token_expires_at
        and now < self._token_expires_at
    ):
      return self._access_token

    self._require_credentials()
    url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"

    try:
      response = requests.get(
          url,
          auth=HTTPBasicAuth(self.consumer_key, self.consumer_secret),
          timeout=self.timeout,
      )
      response.raise_for_status()
      data = response.json()
    except requests.RequestException as exc:
      raise MpesaError(f"Failed to fetch M-Pesa access token: {exc}") from exc
    except ValueError as exc:
      raise MpesaError("Invalid JSON received from M-Pesa OAuth endpoint.") from exc

    token = data.get("access_token")
    if not token:
      raise MpesaError(f"Access token missing in Daraja response: {data}")

    expires_in = int(data.get("expires_in", 3599))
    # Refresh 60 seconds early to avoid edge-of-expiry failures
    self._access_token = str(token)
    self._token_expires_at = now + timedelta(seconds=max(60, expires_in - 60))
    return self._access_token

  def _build_password_and_timestamp(self) -> tuple[str, str]:
    timestamp = datetime.now(self.EAT_TZ).strftime("%Y%m%d%H%M%S")
    raw_password = f"{self.business_shortcode}{self.passkey}{timestamp}"
    password = base64.b64encode(raw_password.encode("utf-8")).decode("utf-8")
    return password, timestamp

  def initiate_stk_push(
      self,
      phone_number: str,
      amount: int | float,
      account_reference: str = "Order1234",
      transaction_desc: str | None = None,
      callback_url: str | None = None,
      transaction_type: str = "CustomerPayBillOnline",
      party_b: str | None = None,
  ) -> dict[str, Any]:
    """Initiates an M-Pesa Express (STK Push) payment prompt."""
    self._require_stk_credentials()

    clean_phone = self.normalize_phone(phone_number)
    clean_amount = int(round(float(amount)))
    if clean_amount < 1:
      raise MpesaError("Amount must be at least 1.")

    resolved_callback = (callback_url or self.default_callback_url).strip()
    if not resolved_callback.startswith("https://"):
      raise MpesaError("CallBackURL must be a publicly accessible HTTPS URL.")

    allowed_tx_types = {"CustomerPayBillOnline", "CustomerBuyGoodsOnline"}
    if transaction_type not in allowed_tx_types:
      raise MpesaError(
          f"Invalid TransactionType '{transaction_type}'. Use one of {sorted(allowed_tx_types)}."
      )

    clean_ref = (account_reference or "Payment").strip()[:12]
    clean_desc = (transaction_desc or f"Payment for {clean_ref}").strip()[:13]
    target_party_b = (party_b or self.party_b).strip()

    token = self.get_access_token()
    password, timestamp = self._build_password_and_timestamp()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {
        "BusinessShortCode": self.business_shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": transaction_type,
        "Amount": clean_amount,
        "PartyA": clean_phone,
        "PartyB": target_party_b,
        "PhoneNumber": clean_phone,
        "CallBackURL": resolved_callback,
        "AccountReference": clean_ref,
        "TransactionDesc": clean_desc,
    }

    url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
    try:
      response = requests.post(
          url, json=payload, headers=headers, timeout=self.timeout
      )
      response.raise_for_status()
      return response.json()
    except requests.RequestException as exc:
      raise MpesaError(f"STK Push request failed: {exc}") from exc
    except ValueError as exc:
      raise MpesaError("Invalid JSON received from M-Pesa STK Push endpoint.") from exc

  def query_stk_status(self, checkout_request_id: str) -> dict[str, Any]:
    """Queries the status of an initiated STK Push transaction."""
    self._require_stk_credentials()
    if not checkout_request_id or not checkout_request_id.strip():
      raise MpesaError("CheckoutRequestID is required.")

    token = self.get_access_token()
    password, timestamp = self._build_password_and_timestamp()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "BusinessShortCode": self.business_shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "CheckoutRequestID": checkout_request_id.strip(),
    }

    url = f"{self.base_url}/mpesa/stkpushquery/v1/query"
    try:
      response = requests.post(
          url, json=payload, headers=headers, timeout=self.timeout
      )
      response.raise_for_status()
      return response.json()
    except requests.RequestException as exc:
      raise MpesaError(f"STK status query failed: {exc}") from exc
    except ValueError as exc:
      raise MpesaError("Invalid JSON received from M-Pesa STK query endpoint.") from exc

  @staticmethod
  def parse_callback(callback_payload: dict[str, Any]) -> dict[str, Any]:
    """Extracts key transaction fields from a Daraja STK Push callback body."""
    stk_callback = (
        callback_payload.get("Body", {}).get("stkCallback", {})
        if isinstance(callback_payload, dict)
        else {}
    )
    result_code = stk_callback.get("ResultCode")
    metadata_items = (
        stk_callback.get("CallbackMetadata", {}).get("Item", [])
        if isinstance(stk_callback.get("CallbackMetadata"), dict)
        else []
    )
    metadata = {
        item.get("Name"): item.get("Value")
        for item in metadata_items
        if isinstance(item, dict) and item.get("Name")
    }

    return {
        "merchant_request_id": stk_callback.get("MerchantRequestID"),
        "checkout_request_id": stk_callback.get("CheckoutRequestID"),
        "result_code": result_code,
        "result_desc": stk_callback.get("ResultDesc"),
        "paid": result_code == 0,
        "amount": metadata.get("Amount"),
        "mpesa_receipt_number": metadata.get("MpesaReceiptNumber"),
        "transaction_date": metadata.get("TransactionDate"),
        "phone_number": metadata.get("PhoneNumber"),
    }


if __name__ == "__main__":
  mpesa = MpesaController(consumer_key="GTf9oRbw4tql8MwbAVgz8rwka9A5jY7ycnrGDGAoImfQ1CcE", consumer_secret="f9q1GZF8jnRY5Ag6xncv8H0XhGvZCrrGLWTexW58gOOdGVsftYo5g0PBPOf2Z5OZ", passkey="bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919")
  try:
    result = mpesa.initiate_stk_push(
        phone_number="0791999321",
        amount=1,
        account_reference="Order1234",
        callback_url="https://thirdly-ateliotic-katina.ngrok-free.dev/",
    )
    print(result)
  except MpesaError as err:
    print("M-Pesa error:", err)