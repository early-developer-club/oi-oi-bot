import ccxt
import requests
from datetime import datetime, timedelta
from typing import Dict, Optional


class BinanceCollector:
    """Binance 거래소에서 Open Interest 데이터를 수집하는 클래스"""

    def __init__(self, api_key: str = '', api_secret: str = ''):
        """
        Args:
            api_key: Binance API 키 (공개 데이터는 불필요)
            api_secret: Binance API 시크릿 (공개 데이터는 불필요)
        """
        self.exchange = ccxt.binance({
            'apiKey': api_key,
            'secret': api_secret,
            'enableRateLimit': True,
            'options': {'defaultType': 'future'}
        })
        self.base_url = 'https://fapi.binance.com'

    def get_current_oi(self, symbol: str = 'BTCUSDT') -> Optional[Dict]:
        """
        현재 Open Interest 데이터를 가져옵니다.

        Args:
            symbol: 거래 심볼 (예: 'BTCUSDT')

        Returns:
            OI 데이터 딕셔너리 또는 None
        """
        try:
            url = f'{self.base_url}/fapi/v1/openInterest'
            params = {'symbol': symbol}
            response = requests.get(url, params=params)

            if response.status_code == 200:
                data = response.json()
                return {
                    'symbol': symbol,
                    'open_interest': float(data['openInterest']),
                    'timestamp': datetime.now()
                }
            else:
                print(f"Error fetching OI: {response.status_code}")
                return None
        except Exception as e:
            print(f"Exception in get_current_oi: {e}")
            return None

    def get_current_price(self, symbol: str = 'BTC/USDT') -> Optional[float]:
        """
        현재 가격을 가져옵니다.

        Args:
            symbol: 거래 심볼 (예: 'BTC/USDT')

        Returns:
            현재 가격 또는 None
        """
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return ticker['last']
        except Exception as e:
            print(f"Exception in get_current_price: {e}")
            return None

    def get_oi_history(self, symbol: str = 'BTCUSDT', period: str = '1d', limit: int = 30) -> Optional[list]:
        """
        과거 Open Interest 데이터를 가져옵니다.

        Args:
            symbol: 거래 심볼
            period: 기간 ('5m', '15m', '30m', '1h', '2h', '4h', '6h', '12h', '1d')
            limit: 가져올 데이터 개수 (최대 500)

        Returns:
            OI 히스토리 리스트 또는 None
        """
        try:
            url = f'{self.base_url}/futures/data/openInterestHist'
            params = {
                'symbol': symbol,
                'period': period,
                'limit': limit
            }
            response = requests.get(url, params=params)

            if response.status_code == 200:
                data = response.json()
                return [{
                    'timestamp': datetime.fromtimestamp(item['timestamp'] / 1000),
                    'sum_open_interest': float(item['sumOpenInterest']),
                    'sum_open_interest_value': float(item['sumOpenInterestValue'])
                } for item in data]
            else:
                print(f"Error fetching OI history: {response.status_code}")
                return None
        except Exception as e:
            print(f"Exception in get_oi_history: {e}")
            return None

    def get_market_cap(self, symbol: str = 'BTC') -> Optional[float]:
        """
        시가총액을 가져옵니다 (CoinGecko API 사용).

        Args:
            symbol: 코인 심볼

        Returns:
            시가총액 (USD) 또는 None
        """
        try:
            coin_id_map = {
                'BTC': 'bitcoin',
                'ETH': 'ethereum'
            }
            coin_id = coin_id_map.get(symbol.upper(), symbol.lower())

            url = f'https://api.coingecko.com/api/v3/simple/price'
            params = {
                'ids': coin_id,
                'vs_currencies': 'usd',
                'include_market_cap': 'true'
            }
            response = requests.get(url, params=params)

            if response.status_code == 200:
                data = response.json()
                return data[coin_id]['usd_market_cap']
            else:
                print(f"Error fetching market cap: {response.status_code}")
                return None
        except Exception as e:
            print(f"Exception in get_market_cap: {e}")
            return None

    def get_all_data(self, symbol: str = 'BTC/USDT') -> Dict:
        """
        분석에 필요한 모든 데이터를 한번에 가져옵니다.

        Args:
            symbol: 거래 심볼

        Returns:
            종합 데이터 딕셔너리
        """
        binance_symbol = symbol.replace('/', '')
        coin_symbol = symbol.split('/')[0]

        current_oi = self.get_current_oi(binance_symbol)
        current_price = self.get_current_price(symbol)
        oi_history = self.get_oi_history(binance_symbol, period='1h', limit=24)
        market_cap = self.get_market_cap(coin_symbol)

        return {
            'symbol': symbol,
            'timestamp': datetime.now(),
            'current_oi': current_oi,
            'current_price': current_price,
            'oi_history_24h': oi_history,
            'market_cap': market_cap
        }
