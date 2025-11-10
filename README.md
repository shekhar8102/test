# Delta Exchange Order Placer

This Python script allows you to place a limit buy order for Bitcoin (BTCUSD) on the Delta Exchange. It also monitors the order's status until it is filled, cancelled, or rejected.

## Prerequisites

- Python 3.6+
- A Delta Exchange account with API keys (API Key and API Secret)

## Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/delta-order-placer.git
    cd delta-order-placer
    ```

2.  **Install the required packages:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up your API credentials:**
    Create a `.env` file in the project's root directory and add your Delta Exchange API key and secret:
    ```
    DELTA_API_KEY=your_api_key
    DELTA_API_SECRET=your_api_secret
    ```

## Usage

You can run the script from the command line, providing the limit price and, optionally, the order size.

```bash
python delta_order_placer.py --limit_price <your_limit_price> --size <order_size>
```

-   `--limit_price`: The limit price for your Bitcoin buy order.
-   `--size`: The size of the order in contracts (defaults to 1).

### Example

```bash
python delta_order_placer.py --limit_price 50000 --size 2
```

This will place a limit buy order for 2 contracts of BTCUSD at a price of 50000. The script will then poll the order's status every 10 seconds until it is filled, cancelled, or rejected.
