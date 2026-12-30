import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, PlainTextResponse
from pydantic import BaseModel

app = FastAPI()
BASE = Path(__file__).parent
HORIZON = "https://api.mainnet.minepi.com"
PRICE_URL = ("https://api.coingecko.com/api/v3/simple/price"
             "?ids=pi-network&vs_currencies=usd,inr")
price_cache = {"at": 0.0, "data": None}


class Wallet(BaseModel):
    address: str


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "coin-day-tracker"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def price():
    # cached for 5 minutes, so CoinGecko's free limit is not hit
    if time.time() - price_cache["at"] > 300:
        try:
            price_cache["data"] = get(PRICE_URL)["pi-network"]
            price_cache["at"] = time.time()
        except (OSError, KeyError, ValueError):
            pass
    return price_cache["data"]


def balances(addr):
    acct = get(f"{HORIZON}/accounts/{addr}")
    free = sum(float(b["balance"]) for b in acct["balances"]
               if b["asset_type"] == "native")
    locked = 0.0
    url = f"{HORIZON}/claimable_balances?claimant={addr}&limit=200"
    while url:
        page = get(url)
        rows = page["_embedded"]["records"]
        locked += sum(float(r["amount"]) for r in rows if r["asset"] == "native")
        url = page["_links"]["next"]["href"] if len(rows) == 200 else None
    return free, locked


def activity(addr):
    url = f"{HORIZON}/accounts/{addr}/operations?order=desc&limit=5"
    out = []
    for op in get(url)["_embedded"]["records"]:
        sent = op.get("from") == addr or op.get("source_account") == addr
        out.append({
            "direction": "From your wallet" if sent else "Incoming",
            "type": op["type"].replace("_", " "),
            "amount": op.get("amount", ""),
            "date": op["created_at"][:10],
        })
    return out


@app.get("/")
def home():
    return FileResponse(BASE / "index.html")


@app.get("/validation-key.txt", response_class=PlainTextResponse)
def validation_key():
    key = os.getenv("VALIDATION_KEY")
    if not key:
        raise HTTPException(404, "VALIDATION_KEY is not set")
    return key


@app.post("/api/report")
def report(wallet: Wallet):
    addr = wallet.address.strip().upper()
    if not re.fullmatch(r"G[A-Z2-7]{55}", addr):
        raise HTTPException(400, "Enter the 56-character public address that starts with G")
    try:
        free, locked = balances(addr)
        ops = activity(addr)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise HTTPException(404, "No mainnet wallet found for this address")
        raise HTTPException(502, "Pi server returned an error. Try again.")
    except OSError:
        raise HTTPException(502, "Could not reach the Pi server. Try again.")
    return {"price": price(), "free": free, "locked": locked, "activity": ops}
