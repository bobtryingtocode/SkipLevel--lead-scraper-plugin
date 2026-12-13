# Polymarket Trading Bot

A 24/7 automated trading bot for Polymarket prediction markets. Scans active
markets via the Gamma API, reads order books from the CLOB, and routes signed
orders through a pluggable strategy engine.

## Architecture

```
polymarket-bot/
├── src/
│   ├── main.py              # Async daemon entry point
│   ├── config.py            # Env-driven configuration
│   ├── logger.py            # Structured logging
│   ├── clients/
│   │   ├── clob_client.py   # py-clob-client wrapper (orders, books)
│   │   └── gamma_client.py  # Gamma REST wrapper (market metadata)
│   ├── wallet/
│   │   └── wallet_manager.py  # web3.py signer for Polygon
│   ├── strategy/
│   │   ├── base.py          # Strategy interface
│   │   └── example_strategy.py  # Placeholder mid-price strategy
│   ├── scanner/
│   │   └── market_scanner.py  # 24/7 scan loop with backoff
│   ├── execution/
│   │   └── executor.py      # Order placement + risk checks
│   ├── journal.py           # SQLite trade journal (trades.db)
│   └── report.py            # `python -m src.report` Markdown report CLI
├── requirements.txt
└── .env.example
```

## Setup

1. Install Python 3.11+ and create a venv.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in your **burner wallet** key + RPC URL.
4. `python -m src.main`

## Trade tracking

Every signal — submitted, rejected by risk caps, or errored — is written to a
SQLite journal at `polymarket-bot/trades.db`. Generate a Markdown report at
any time:

```
python -m src.report                  # print to stdout
python -m src.report --out report.md  # write to file
python -m src.report --limit 200      # include more recent rows
```

The report shows totals, notional traded by side, status breakdown, and the
most recent orders with their reasons.

## Security

- Never commit `.env` (already in `.gitignore`).
- Use a dedicated burner wallet funded with only what you intend to trade.
- The bot signs locally; private keys never leave the host process.

## Deployment

Serverless platforms (Vercel, Netlify, Lambda) are unsuitable — they time out
and bill per-invocation, breaking the persistent scan loop. Recommended:

| Platform        | Why                                                          |
|-----------------|--------------------------------------------------------------|
| **Railway**     | Easiest persistent worker; free tier ok for prototyping.     |
| **Fly.io**      | Cheap always-on VM, Polygon RPC latency is acceptable.       |
| **DigitalOcean Droplet** | $6/mo, full control, run under `systemd` or `tmux`. |
| **AWS EC2 t4g.nano** | Cheapest sustained option, ARM-friendly Python builds.  |

Run under a process supervisor (`systemd`, `pm2`, `supervisord`) so the bot
restarts on crash.
