import requests
import time

url = "https://api.india.delta.exchange/v2/history/candles"

end = int(time.time())
start = end - (10 * 24 * 60 * 60)

params = {
    "resolution": "1d",
    "symbol": "PAXGUSD",
    "start": start,
    "end": end
}

r = requests.get(url, params=params)

print(r.url)
print(r.status_code)
print(r.text[:1000])