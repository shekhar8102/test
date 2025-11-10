import argparse
import hashlib
import hmac
import json
import os
import time
from dotenv import load_dotenv
import requests

load_dotenv()


class DeltaAPI:
    def __init__(self, api_key, api_secret, base_url="https://api.delta.exchange"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url

    def _generate_signature(self, method, path, query_string="", payload=""):
        timestamp = str(int(time.time()))
        signature_data = method + timestamp + path + query_string + payload
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            signature_data.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return timestamp, signature

    def _request(self, method, path, params=None, data=None):
        query_string = f"?{requests.compat.urlencode(params)}" if params else ""
        payload = json.dumps(data) if data else ""
        timestamp, signature = self._generate_signature(
            method, path, query_string, payload
        )
        headers = {
            "api-key": self.api_key,
            "timestamp": timestamp,
            "signature": signature,
            "User-Agent": "delta-order-placer/1.0",
            "Content-Type": "application/json",
        }
        url = f"{self.base_url}{path}{query_string}"
        try:
            response = requests.request(
                method, url, headers=headers, data=payload, timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error making request to Delta Exchange: {e}")
            if e.response:
                print(f"Response content: {e.response.content.decode()}")
            return None

    def get_product_id(self, symbol):
        path = f"/v2/products"
        products = self._request("GET", path)
        if products:
            for product in products.get("result", []):
                if product["symbol"] == symbol:
                    return product["id"]
        return None

    def place_limit_order(self, product_id, size, limit_price, side):
        path = "/v2/orders"
        order_data = {
            "product_id": product_id,
            "size": size,
            "limit_price": str(limit_price),
            "side": side,
            "order_type": "limit_order",
        }
        return self._request("POST", path, data=order_data)

    def get_order_status(self, order_id):
        path = f"/v2/orders/{order_id}"
        return self._request("GET", path)


def main():
    parser = argparse.ArgumentParser(
        description="Place a limit buy order for Bitcoin on Delta Exchange."
    )
    parser.add_argument(
        "--limit_price", type=float, required=True, help="Limit price for the Bitcoin order."
    )
    parser.add_argument(
        "--size", type=int, default=1, help="Order size in contracts."
    )
    args = parser.parse_args()

    api_key = os.getenv("DELTA_API_KEY")
    api_secret = os.getenv("DELTA_API_SECRET")

    if not api_key or not api_secret:
        print("Error: DELTA_API_KEY and DELTA_API_SECRET must be set as environment variables.")
        return

    delta_api = DeltaAPI(api_key, api_secret)

    product_symbol = "BTCUSD"
    product_id = delta_api.get_product_id(product_symbol)

    if not product_id:
        print(f"Error: Could not find product ID for symbol {product_symbol}")
        return

    print(f"Placing a limit buy order for {args.size} contract(s) of {product_symbol} at a limit price of {args.limit_price}...")
    order = delta_api.place_limit_order(
        product_id, args.size, args.limit_price, "buy"
    )

    if order and order.get("id"):
        order_id = order["id"]
        print(f"Order placed successfully. Order ID: {order_id}")

        while True:
            status = delta_api.get_order_status(order_id)
            if status and status.get("state"):
                order_state = status["state"]
                print(f"Order status: {order_state}")
                if order_state == "filled":
                    print("Order has been filled.")
                    break
                elif order_state in ["cancelled", "rejected"]:
                    print("Order was not filled.")
                    break
            else:
                print("Could not retrieve order status.")
            time.sleep(10)  # Poll every 10 seconds
    else:
        print("Failed to place order.")
        if order:
            print(f"Response: {order}")


if __name__ == "__main__":
    main()
