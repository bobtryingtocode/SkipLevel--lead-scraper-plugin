"""Render a Markdown report from the trade journal.

Usage:
    python -m src.report                 # stdout
    python -m src.report --out report.md
    python -m src.report --limit 100
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .journal import DEFAULT_DB_PATH, TradeJournal


def render(journal: TradeJournal, limit: int) -> str:
    stats = journal.stats()
    rows = journal.recent(limit=limit)

    lines: list[str] = []
    lines.append("# Polymarket Bot Trade Report\n")
    lines.append("## Summary\n")
    lines.append(f"- Total submitted/filled: **{stats['total']}**")
    lines.append(f"- Notional traded: **${stats['notional_usdc']}**")
    lines.append(f"- Buy notional: ${stats['buy_usdc']}")
    lines.append(f"- Sell notional: ${stats['sell_usdc']}")
    lines.append("- By status:")
    for status, n in sorted(stats["by_status"].items()):
        lines.append(f"  - `{status}`: {n}")
    lines.append("")
    lines.append(f"## Recent orders (last {limit})\n")
    lines.append("| ts | strategy | side | token_id | price | size_usdc | status | reason |")
    lines.append("|----|----------|------|----------|-------|-----------|--------|--------|")
    for r in rows:
        token = r["token_id"]
        short_token = token[:10] + "…" if len(token) > 12 else token
        reason = (r["reason"] or "")[:40].replace("|", "/")
        lines.append(
            f"| {r['ts']} | {r['strategy']} | {r['side']} | `{short_token}` | "
            f"{r['price']} | {r['size_usdc']} | {r['status']} | {reason} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Trade journal report")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="Path to trades.db")
    parser.add_argument("--limit", type=int, default=50)
    parser.add_argument("--out", type=Path, help="Write Markdown to this file")
    args = parser.parse_args()

    journal = TradeJournal(db_path=args.db)
    md = render(journal, limit=args.limit)
    if args.out:
        args.out.write_text(md)
        print(f"wrote {args.out}")
    else:
        print(md)


if __name__ == "__main__":
    main()
