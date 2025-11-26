import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    BINANCE_API_KEY = os.getenv('BINANCE_API_KEY', '')
    BINANCE_API_SECRET = os.getenv('BINANCE_API_SECRET', '')
    TESTNET = os.getenv('TESTNET', 'True').lower() == 'true'

    TESTNET_BASE_URL = 'https://testnet.binancefuture.com'
    LIVE_BASE_URL = 'https://fapi.binance.com'

    @classmethod
    def validate(cls) -> bool:
        if not cls.BINANCE_API_KEY or not cls.BINANCE_API_SECRET:
            return False
        if cls.BINANCE_API_KEY == 'dummy_api_key_replace_with_your_actual_key':
            return False
        return True

    @classmethod
    def get_base_url(cls) -> str:
        return cls.TESTNET_BASE_URL if cls.TESTNET else cls.LIVE_BASE_URL
