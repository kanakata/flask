import base64
from datetime import datetime
import requests
from requests.auth import HTTPBasicAuth

# 1. Sandbox Credentials (store these in environment variables in production)
CONSUMER_KEY = "YOUR_CONSUMER_KEY"
CONSUMER_SECRET = "YOUR_CONSUMER_SECRET"
BUSINESS_SHORTCODE = "174379"  # Default Daraja sandbox Paybill
PASSKEY = "YOUR_SANDBOX_PASSKEY"
BASE_URL = "https://sandbox.safaricom.co.ke"  # Use https://api.safaricom.co.ke for live


def get_access_token():
  """Fetches the OAuth2 access token valid for 3599 seconds (~1 hour)."""
  url = f"{BASE_URL}/oauth/v1/generate?grant_type=client_credentials"
  response = requests.get(
      url, auth=HTTPBasicAuth(CONSUMER_KEY, CONSUMER_SECRET), timeout=15
  )
  response.raise_for_status()
  return response.json()["access_token"]


def initiate_stk_push(phone_number: str, amount: int, callback_url: str):
  """Sends an M-Pesa Express (STK Push) payment prompt to a customer's phone."""
  access_token = get_access_token()

  # Timestamp format: YYYYMMDDHHMMSS
  timestamp = datetime.now().strftime("%Y%m%d%H%M%S")

  # Password is Base64(Shortcode + Passkey + Timestamp)
  raw_password = f"{BUSINESS_SHORTCODE}{PASSKEY}{timestamp}"
  password = base64.b64encode(raw_password.encode("utf-8")).decode("utf-8")

  headers = {
      "Authorization": f"Bearer {access_token}",
      "Content-Type": "application/json",
  }

  payload = {
      "BusinessShortCode": BUSINESS_SHORTCODE,
      "Password": password,
      "Timestamp": timestamp,
      "TransactionType": (
          "CustomerPayBillOnline"
      ),  # Use "CustomerBuyGoodsOnline" for Till numbers
      "Amount": amount,
      "PartyA": phone_number,  # Format: 2547XXXXXXXX
      "PartyB": BUSINESS_SHORTCODE,
      "PhoneNumber": phone_number,  # Format: 2547XXXXXXXX
      "CallBackURL": callback_url,  # Must be a publicly accessible HTTPS URL
      "AccountReference": "Order1234",
      "TransactionDesc": "Payment for Order 1234",
  }

  stk_url = f"{BASE_URL}/mpesa/stkpush/v1/processrequest"
  response = requests.post(stk_url, json=payload, headers=headers, timeout=15)
  response.raise_for_status()
  return response.json()


if __name__ == "__main__":
  result = initiate_stk_push(
      phone_number="254712345678",
      amount=1,
      callback_url="https://your-domain.com/mpesa/callback",
  )
  print(result)