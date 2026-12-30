# Coin Day Tracker

A read-only Pi Network wallet tracker that runs inside Pi Browser.

**Live:** https://coin-day-tracker.onrender.com (sign-in works only in Pi Browser)

## Features

- Pi price in USD and INR
- Wallet balance, split into account and locked or claimable amounts
- Last five wallet operations
- Pi username sign-in

## Safety

The app asks only for your **public** wallet address (starts with `G`).
It never asks for your passphrase and cannot move funds.
The address is remembered in your browser and sent to the server
only to look up public blockchain data. The server does not save it.

## Tech

- FastAPI backend
- Plain HTML, CSS and JavaScript frontend
- Pi SDK for sign-in (app registered on Pi Testnet)
- Pi mainnet Horizon API for wallet data
- CoinGecko API for price (cached for 5 minutes)
- Hosted on Render

## Run locally

```
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Sign-in will not work outside Pi Browser.

## Configuration

| Variable | Purpose |
|---|---|
| `VALIDATION_KEY` | Pi domain ownership key |

## Limitations

- The displayed username is for show only; the server does not verify sign-in.
- Render's free plan sleeps when idle, so the first load can be slow.
