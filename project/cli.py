import os
import sys
from dotenv import load_dotenv
from colorama import init, Fore, Style
from trading_bot import TradingBot

init(autoreset=True)


class TradingBotCLI:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.api_secret = os.getenv('BINANCE_API_SECRET')
        self.testnet = os.getenv('TESTNET', 'True').lower() == 'true'

        if not self.api_key or not self.api_secret:
            print(f"{Fore.RED}Error: API credentials not found in .env file")
            print(f"{Fore.YELLOW}Please update the .env file with your Binance API credentials")
            sys.exit(1)

        self.bot = TradingBot(self.api_key, self.api_secret, self.testnet)
        self.running = True

    def print_header(self):
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}  Binance Futures Trading Bot - {'TESTNET' if self.testnet else 'LIVE'} Mode")
        print(f"{Fore.CYAN}{'='*60}\n")

    def print_menu(self):
        print(f"{Fore.GREEN}Available Commands:")
        print(f"  {Fore.YELLOW}1{Fore.WHITE} - Place Market Order")
        print(f"  {Fore.YELLOW}2{Fore.WHITE} - Place Limit Order")
        print(f"  {Fore.YELLOW}3{Fore.WHITE} - Place Stop-Limit Order")
        print(f"  {Fore.YELLOW}4{Fore.WHITE} - Check Symbol Price")
        print(f"  {Fore.YELLOW}5{Fore.WHITE} - View Open Orders")
        print(f"  {Fore.YELLOW}6{Fore.WHITE} - Cancel Order")
        print(f"  {Fore.YELLOW}7{Fore.WHITE} - Check Order Status")
        print(f"  {Fore.YELLOW}8{Fore.WHITE} - View Account Balance")
        print(f"  {Fore.YELLOW}9{Fore.WHITE} - Exit")
        print()

    def get_input(self, prompt: str, input_type=str, allow_empty: bool = False):
        while True:
            try:
                user_input = input(f"{Fore.CYAN}{prompt}: {Style.RESET_ALL}")
                if not user_input and not allow_empty:
                    print(f"{Fore.RED}Input cannot be empty. Please try again.")
                    continue
                if input_type == float:
                    return float(user_input)
                elif input_type == int:
                    return int(user_input)
                return user_input.strip()
            except ValueError:
                print(f"{Fore.RED}Invalid input. Please enter a valid {input_type.__name__}.")
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Operation cancelled.")
                return None

    def handle_market_order(self):
        print(f"\n{Fore.CYAN}--- Market Order ---")
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)").upper()
        if not symbol:
            return

        side = self.get_input("Enter side (BUY/SELL)").upper()
        if side not in ['BUY', 'SELL']:
            print(f"{Fore.RED}Invalid side. Must be BUY or SELL.")
            return

        quantity = self.get_input("Enter quantity", float)
        if quantity is None or quantity <= 0:
            print(f"{Fore.RED}Invalid quantity.")
            return

        confirm = self.get_input(
            f"Confirm MARKET {side} {quantity} {symbol}? (yes/no)"
        ).lower()

        if confirm == 'yes':
            result = self.bot.place_market_order(symbol, side, quantity)
            if result:
                print(f"{Fore.GREEN}Order placed successfully!")
                self.print_order_details(result)
            else:
                print(f"{Fore.RED}Failed to place order. Check logs for details.")
        else:
            print(f"{Fore.YELLOW}Order cancelled.")

    def handle_limit_order(self):
        print(f"\n{Fore.CYAN}--- Limit Order ---")
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)").upper()
        if not symbol:
            return

        side = self.get_input("Enter side (BUY/SELL)").upper()
        if side not in ['BUY', 'SELL']:
            print(f"{Fore.RED}Invalid side. Must be BUY or SELL.")
            return

        quantity = self.get_input("Enter quantity", float)
        if quantity is None or quantity <= 0:
            print(f"{Fore.RED}Invalid quantity.")
            return

        price = self.get_input("Enter limit price", float)
        if price is None or price <= 0:
            print(f"{Fore.RED}Invalid price.")
            return

        confirm = self.get_input(
            f"Confirm LIMIT {side} {quantity} {symbol} at {price}? (yes/no)"
        ).lower()

        if confirm == 'yes':
            result = self.bot.place_limit_order(symbol, side, quantity, price)
            if result:
                print(f"{Fore.GREEN}Order placed successfully!")
                self.print_order_details(result)
            else:
                print(f"{Fore.RED}Failed to place order. Check logs for details.")
        else:
            print(f"{Fore.YELLOW}Order cancelled.")

    def handle_stop_limit_order(self):
        print(f"\n{Fore.CYAN}--- Stop-Limit Order ---")
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)").upper()
        if not symbol:
            return

        side = self.get_input("Enter side (BUY/SELL)").upper()
        if side not in ['BUY', 'SELL']:
            print(f"{Fore.RED}Invalid side. Must be BUY or SELL.")
            return

        quantity = self.get_input("Enter quantity", float)
        if quantity is None or quantity <= 0:
            print(f"{Fore.RED}Invalid quantity.")
            return

        stop_price = self.get_input("Enter stop price", float)
        if stop_price is None or stop_price <= 0:
            print(f"{Fore.RED}Invalid stop price.")
            return

        limit_price = self.get_input("Enter limit price", float)
        if limit_price is None or limit_price <= 0:
            print(f"{Fore.RED}Invalid limit price.")
            return

        confirm = self.get_input(
            f"Confirm STOP-LIMIT {side} {quantity} {symbol} "
            f"(Stop: {stop_price}, Limit: {limit_price})? (yes/no)"
        ).lower()

        if confirm == 'yes':
            result = self.bot.place_stop_limit_order(
                symbol, side, quantity, limit_price, stop_price
            )
            if result:
                print(f"{Fore.GREEN}Order placed successfully!")
                self.print_order_details(result)
            else:
                print(f"{Fore.RED}Failed to place order. Check logs for details.")
        else:
            print(f"{Fore.YELLOW}Order cancelled.")

    def handle_check_price(self):
        print(f"\n{Fore.CYAN}--- Check Symbol Price ---")
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)").upper()
        if not symbol:
            return

        price = self.bot.get_symbol_price(symbol)
        if price:
            print(f"{Fore.GREEN}{symbol} Current Price: {Fore.WHITE}{price}")
        else:
            print(f"{Fore.RED}Failed to fetch price. Check logs for details.")

    def handle_view_open_orders(self):
        print(f"\n{Fore.CYAN}--- Open Orders ---")
        symbol = self.get_input(
            "Enter symbol (leave empty for all symbols)",
            allow_empty=True
        )

        orders = self.bot.get_open_orders(symbol if symbol else None)
        if orders is not None:
            if len(orders) == 0:
                print(f"{Fore.YELLOW}No open orders found.")
            else:
                print(f"{Fore.GREEN}Found {len(orders)} open order(s):\n")
                for order in orders:
                    self.print_order_details(order)
                    print()
        else:
            print(f"{Fore.RED}Failed to fetch orders. Check logs for details.")

    def handle_cancel_order(self):
        print(f"\n{Fore.CYAN}--- Cancel Order ---")
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)").upper()
        if not symbol:
            return

        order_id = self.get_input("Enter order ID", int)
        if order_id is None:
            return

        confirm = self.get_input(
            f"Confirm cancel order {order_id} for {symbol}? (yes/no)"
        ).lower()

        if confirm == 'yes':
            result = self.bot.cancel_order(symbol, order_id)
            if result:
                print(f"{Fore.GREEN}Order cancelled successfully!")
            else:
                print(f"{Fore.RED}Failed to cancel order. Check logs for details.")
        else:
            print(f"{Fore.YELLOW}Cancellation aborted.")

    def handle_check_order_status(self):
        print(f"\n{Fore.CYAN}--- Check Order Status ---")
        symbol = self.get_input("Enter symbol (e.g., BTCUSDT)").upper()
        if not symbol:
            return

        order_id = self.get_input("Enter order ID", int)
        if order_id is None:
            return

        order = self.bot.get_order_status(symbol, order_id)
        if order:
            self.print_order_details(order)
        else:
            print(f"{Fore.RED}Failed to fetch order status. Check logs for details.")

    def handle_view_balance(self):
        print(f"\n{Fore.CYAN}--- Account Balance ---")
        balance = self.bot.get_account_balance()
        if balance:
            print(f"{Fore.GREEN}Account Balances:")
            for asset in balance:
                if float(asset['balance']) > 0:
                    print(f"  {Fore.YELLOW}{asset['asset']}: {Fore.WHITE}{asset['balance']}")
        else:
            print(f"{Fore.RED}Failed to fetch balance. Check logs for details.")

    def print_order_details(self, order: dict):
        print(f"{Fore.GREEN}Order Details:")
        print(f"  {Fore.YELLOW}Order ID: {Fore.WHITE}{order.get('orderId', 'N/A')}")
        print(f"  {Fore.YELLOW}Symbol: {Fore.WHITE}{order.get('symbol', 'N/A')}")
        print(f"  {Fore.YELLOW}Side: {Fore.WHITE}{order.get('side', 'N/A')}")
        print(f"  {Fore.YELLOW}Type: {Fore.WHITE}{order.get('type', 'N/A')}")
        print(f"  {Fore.YELLOW}Status: {Fore.WHITE}{order.get('status', 'N/A')}")
        print(f"  {Fore.YELLOW}Quantity: {Fore.WHITE}{order.get('origQty', 'N/A')}")
        print(f"  {Fore.YELLOW}Price: {Fore.WHITE}{order.get('price', 'N/A')}")
        if 'stopPrice' in order and order['stopPrice']:
            print(f"  {Fore.YELLOW}Stop Price: {Fore.WHITE}{order['stopPrice']}")
        print(f"  {Fore.YELLOW}Time in Force: {Fore.WHITE}{order.get('timeInForce', 'N/A')}")

    def run(self):
        self.print_header()
        print(f"{Fore.GREEN}Welcome to the Binance Futures Trading Bot!")
        print(f"{Fore.YELLOW}Warning: {'Test mode - No real funds at risk' if self.testnet else 'LIVE MODE - Real funds at risk!'}\n")

        while self.running:
            try:
                self.print_menu()
                choice = self.get_input("Enter your choice")

                if choice == '1':
                    self.handle_market_order()
                elif choice == '2':
                    self.handle_limit_order()
                elif choice == '3':
                    self.handle_stop_limit_order()
                elif choice == '4':
                    self.handle_check_price()
                elif choice == '5':
                    self.handle_view_open_orders()
                elif choice == '6':
                    self.handle_cancel_order()
                elif choice == '7':
                    self.handle_check_order_status()
                elif choice == '8':
                    self.handle_view_balance()
                elif choice == '9':
                    print(f"\n{Fore.GREEN}Thank you for using the Trading Bot. Goodbye!")
                    self.running = False
                else:
                    print(f"{Fore.RED}Invalid choice. Please try again.")

            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Shutting down...")
                self.running = False
            except Exception as e:
                print(f"{Fore.RED}An error occurred: {str(e)}")
                print(f"{Fore.YELLOW}Check the logs for more details.")


if __name__ == "__main__":
    cli = TradingBotCLI()
    cli.run()
