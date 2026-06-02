import hashlib
import hmac
import time
import urllib.parse
import requests
import logging

class BinanceFuturesClient:
    """
    Direct REST API client wrapper for Binance Futures Testnet (USDT-M).
    Handles time synchronization, HMAC-SHA256 signatures, and HTTP requests.
    """
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.logger = logging.getLogger("trading_bot")
        
        # Calculate clock skew/offset relative to Binance server
        self.time_offset = self._sync_server_time()
        
    def _sync_server_time(self) -> int:
        """Fetches the current server time and calculates offset from local time."""
        url = f"{self.BASE_URL}/fapi/v1/time"
        try:
            local_before = int(time.time() * 1000)
            res = requests.get(url, timeout=10)
            local_after = int(time.time() * 1000)
            
            if res.status_code == 200:
                server_time = res.json()["serverTime"]
                # Approximate local time as the midpoint of request duration
                local_midpoint = (local_before + local_after) // 2
                offset = server_time - local_midpoint
                self.logger.info(f"Server time synced. Clock offset: {offset} ms")
                return offset
            else:
                self.logger.warning(f"Failed to sync server time: {res.text}. Defaulting to offset 0.")
        except Exception as e:
            self.logger.warning(f"Failed to connect for server time sync: {e}. Defaulting to offset 0.")
            
        return 0

    def _get_timestamp(self) -> int:
        """Returns synchronized timestamp in milliseconds."""
        return int(time.time() * 1000) + self.time_offset

    def _sign(self, query_string: str) -> str:
        """Generates HMAC-SHA256 signature for signed endpoints."""
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def _get_headers(self) -> dict:
        """Returns standard headers containing the API Key."""
        return {
            "Content-Type": "application/x-www-form-urlencoded",
            "X-MBX-APIKEY": self.api_key
        }

    def request(self, method: str, path: str, params: dict = None, signed: bool = True) -> dict:
        """Executes a requests call against the Binance Futures Testnet API."""
        url = f"{self.BASE_URL}{path}"
        req_params = params.copy() if params else {}
        
        if signed:
            # Inject synchronized timestamp
            req_params["timestamp"] = self._get_timestamp()
            
            # Construct query string and generate signature
            query_string = urllib.parse.urlencode(req_params)
            req_params["signature"] = self._sign(query_string)

        headers = self._get_headers()
        self.logger.info(f"Sending API Request: {method} {path} - Params: {req_params}")
        
        try:
            if method.upper() == "POST":
                # POST payload should be sent as urlencoded data/params
                response = requests.post(url, headers=headers, data=req_params, timeout=15)
            elif method.upper() == "GET":
                response = requests.get(url, headers=headers, params=req_params, timeout=15)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers, params=req_params, timeout=15)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            # Log status code and raw response
            self.logger.info(f"API Response status: {response.status_code}")
            
            try:
                response_json = response.json()
            except ValueError:
                response_json = {"error_msg": response.text}

            self.logger.info(f"API Response content: {response_json}")
            
            # Check for API failure
            if not response.ok:
                err_code = response_json.get("code", "UNKNOWN")
                err_msg = response_json.get("msg", response.text)
                raise Exception(f"Binance API Error (Status {response.status_code}, Code {err_code}): {err_msg}")
                
            return response_json
            
        except requests.exceptions.RequestException as re:
            self.logger.error(f"Network error during request: {re}", exc_info=True)
            raise ConnectionError(f"Network failure connecting to Binance Testnet: {re}")
        except Exception as e:
            self.logger.error(f"Error during request execution: {e}", exc_info=True)
            raise e
