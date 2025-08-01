import requests
import time

API_URL = "https://api.coingecko.com/api/v3/simple/price"

def get_crypto_price(crypto="bitcoin", currency="usd"):
    try:
        response = requests.get(API_URL, params={"ids": crypto, "vs_currencies": currency})
        data = response.json()
        return data[crypto][currency]
    except Exception as e:
        print("Error fetching data:", e)
        return None

if __name__ == "__main__":
    crypto_name = input("Enter cryptocurrency (e.g., bitcoin, ethereum): ")
    currency = input("Enter currency (e.g., usd, php): ")

    while True:
        price = get_crypto_price(crypto_name, currency)
        if price:
            print(f"The current price of {crypto_name} in {currency.upper()} is: {price}")
        time.sleep(10)  # fetch every 10 seconds
