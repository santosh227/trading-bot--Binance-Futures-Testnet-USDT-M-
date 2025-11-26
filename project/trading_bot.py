import logging
from datetime import datetime
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from typing import Optional, Dict, Any


class TradingBot:
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        self.api_key = api_key
        self.api_secret = api_secret
        self.testnet = testnet

        if testnet:
            self.client = Client(api_key, api_secret, testnet=True)
            self.client.API_URL = 'https://testnet.binancefuture.com'
        else:
            self.client = Client(api_key, api_secret)

        self.logger = self._setup_logger()
        self.logger.info("Trading Bot initialized in {} mode".format("TESTNET" if testnet else "LIVE"))

    def _setup_logger(self) -> logging.Logger:
        logger = logging.getLogger('TradingBot')
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.FileHandler('trading_bot.log')
            handler.setLevel(logging.INFO)

            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)

        return logger

    def get_account_balance(self) -> Optional[Dict[str, Any]]:
        try:
            self.logger.info("Fetching account balance...")
            balance = self.client.futures_account_balance()
            self.logger.info(f"Account balance retrieved successfully")
            return balance
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error fetching account balance: {str(e)}")
            return None

    def place_market_order(
        self,
        symbol: str,
        side: str,
        quantity: float
    ) -> Optional[Dict[str, Any]]:
        try:
            side = side.upper()
            if side not in ['BUY', 'SELL']:
                self.logger.error(f"Invalid side: {side}. Must be 'BUY' or 'SELL'")
                return None

            self.logger.info(f"Placing MARKET {side} order: {symbol} - Quantity: {quantity}")

            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity
            )

            self.logger.info(f"Market order placed successfully: Order ID {order['orderId']}")
            self.logger.info(f"Order details: {order}")
            return order

        except BinanceOrderException as e:
            self.logger.error(f"Binance Order Error: {e.status_code} - {e.message}")
            return None
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error placing market order: {str(e)}")
            return None

    def place_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        time_in_force: str = 'GTC'
    ) -> Optional[Dict[str, Any]]:
        try:
            side = side.upper()
            if side not in ['BUY', 'SELL']:
                self.logger.error(f"Invalid side: {side}. Must be 'BUY' or 'SELL'")
                return None

            self.logger.info(
                f"Placing LIMIT {side} order: {symbol} - "
                f"Quantity: {quantity} - Price: {price}"
            )

            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price
            )

            self.logger.info(f"Limit order placed successfully: Order ID {order['orderId']}")
            self.logger.info(f"Order details: {order}")
            return order

        except BinanceOrderException as e:
            self.logger.error(f"Binance Order Error: {e.status_code} - {e.message}")
            return None
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error placing limit order: {str(e)}")
            return None

    def place_stop_limit_order(
        self,
        symbol: str,
        side: str,
        quantity: float,
        price: float,
        stop_price: float,
        time_in_force: str = 'GTC'
    ) -> Optional[Dict[str, Any]]:
        try:
            side = side.upper()
            if side not in ['BUY', 'SELL']:
                self.logger.error(f"Invalid side: {side}. Must be 'BUY' or 'SELL'")
                return None

            self.logger.info(
                f"Placing STOP_LIMIT {side} order: {symbol} - "
                f"Quantity: {quantity} - Price: {price} - Stop Price: {stop_price}"
            )

            order = self.client.futures_create_order(
                symbol=symbol,
                side=side,
                type='STOP',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price,
                stopPrice=stop_price
            )

            self.logger.info(f"Stop-limit order placed successfully: Order ID {order['orderId']}")
            self.logger.info(f"Order details: {order}")
            return order

        except BinanceOrderException as e:
            self.logger.error(f"Binance Order Error: {e.status_code} - {e.message}")
            return None
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error placing stop-limit order: {str(e)}")
            return None

    def get_symbol_price(self, symbol: str) -> Optional[float]:
        try:
            self.logger.info(f"Fetching current price for {symbol}...")
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            price = float(ticker['price'])
            self.logger.info(f"{symbol} current price: {price}")
            return price
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error fetching symbol price: {str(e)}")
            return None

    def get_open_orders(self, symbol: Optional[str] = None) -> Optional[list]:
        try:
            self.logger.info(f"Fetching open orders{' for ' + symbol if symbol else ''}...")
            if symbol:
                orders = self.client.futures_get_open_orders(symbol=symbol)
            else:
                orders = self.client.futures_get_open_orders()

            self.logger.info(f"Found {len(orders)} open order(s)")
            return orders
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error fetching open orders: {str(e)}")
            return None

    def cancel_order(self, symbol: str, order_id: int) -> Optional[Dict[str, Any]]:
        try:
            self.logger.info(f"Cancelling order {order_id} for {symbol}...")
            result = self.client.futures_cancel_order(symbol=symbol, orderId=order_id)
            self.logger.info(f"Order {order_id} cancelled successfully")
            return result
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error cancelling order: {str(e)}")
            return None

    def get_order_status(self, symbol: str, order_id: int) -> Optional[Dict[str, Any]]:
        try:
            self.logger.info(f"Fetching order status for Order ID: {order_id}...")
            order = self.client.futures_get_order(symbol=symbol, orderId=order_id)
            self.logger.info(f"Order status: {order['status']}")
            return order
        except BinanceAPIException as e:
            self.logger.error(f"Binance API Error: {e.status_code} - {e.message}")
            return None
        except Exception as e:
            self.logger.error(f"Error fetching order status: {str(e)}")
            return None
