import requests
import requests.auth
class Mpesa:
    def __init__(self):
        # only for testing  credentials to be loaded from .env
        self.PASSKEY = "bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919"
        self.CONSUMER_KEY = "GTf9oRbw4tql8MwbAVgz8rwka9A5jY7ycnrGDGAoImfQ1CcE"
        self.CONSUMER_SECRET = "f9q1GZF8jnRY5Ag6xncv8H0XhGvZCrrGLWTexW58gOOdGVsftYo5g0PBPOf2Z5OZ"
        self.SHORTCODE = "174379"
        
    @staticmethod
    def pay(self, phone_number:int|str)-> bool:
            return self.accessToken()
        
    # access token generation
    def accessToken(self)-> str|int:
        access_token_url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
        access_token = requests.get(
            url=access_token_url,
            auth=requests.auth.HTTPBasicAuth(self.CONSUMER_KEY , self.CONSUMER_SECRET)
        )
        return access_token.json()
        
mpesa = Mpesa

print(mpesa.pay(phone_number="0185442189"))   