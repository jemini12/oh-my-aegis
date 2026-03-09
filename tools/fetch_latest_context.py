#!/usr/bin/env python3
"""
Utility script to pull the latest market and news context from external sources.

Fetches quotes from Yahoo Finance and headlines from Google News RSS so the
parallel analyst harness can work with fresh evidence before drafting memos.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import ssl
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any


USER_AGENT = "Mozilla/5.0 (Codex Decision Engine)"
DEFAULT_TIMEOUT_SECONDS = 12
DEFAULT_RETRIES = 2
JsonDict = dict[str, Any]

try:
    import certifi
except Exception:
    certifi = None


def _build_ssl_context(ca_bundle: str | None) -> ssl.SSLContext:
    if ca_bundle:
        return ssl.create_default_context(cafile=ca_bundle)

    env_bundle = os.getenv("SSL_CERT_FILE", "").strip()
    if env_bundle:
        return ssl.create_default_context(cafile=env_bundle)

    if certifi is not None:
        return ssl.create_default_context(cafile=certifi.where())

    return ssl.create_default_context()


def _http_get(url: str, timeout_seconds: int, retries: int, ssl_context: ssl.SSLContext) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_error: Exception | None = None
    for attempt in range(max(retries, 0) + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout_seconds, context=ssl_context) as response:
                return response.read()
        except Exception as exc:
            last_error = exc
            if attempt == retries:
                break
    raise RuntimeError(f"HTTP GET failed for {url}: {last_error}")


def _to_iso(timestamp: int | None) -> str | None:
    if timestamp is None:
        return None
    return dt.datetime.fromtimestamp(timestamp, tz=dt.timezone.utc).isoformat().replace("+00:00", "Z")


def _parse_pub_date(value: str | None) -> str | None:
    if not value:
        return None
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    except Exception:
        return value


def _parse_iso(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        normalized = value.replace("Z", "+00:00")
        parsed = dt.datetime.fromisoformat(normalized)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=dt.timezone.utc)
        return parsed.astimezone(dt.timezone.utc)
    except Exception:
        return None


def _age_minutes(now_utc: dt.datetime, timestamp: str | None) -> float | None:
    parsed = _parse_iso(timestamp)
    if parsed is None:
        return None
    return max(0.0, (now_utc - parsed).total_seconds() / 60.0)


def _fetch_quote_from_chart(symbol: str, timeout_seconds: int, retries: int, ssl_context: ssl.SSLContext) -> JsonDict:
    safe_symbol = urllib.parse.quote(symbol, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{safe_symbol}?interval=1d&range=1d"
    payload = json.loads(_http_get(url, timeout_seconds=timeout_seconds, retries=retries, ssl_context=ssl_context))
    result = payload.get("chart", {}).get("result", [])
    if not result:
        raise RuntimeError(f"Chart response missing result for {symbol}")

    meta = result[0].get("meta", {})
    market_time = meta.get("regularMarketTime")
    return {
        "symbol": meta.get("symbol") or symbol,
        "shortName": meta.get("shortName") or meta.get("longName") or meta.get("instrumentType") or symbol,
        "price": meta.get("regularMarketPrice"),
        "change": meta.get("regularMarketPrice") - meta.get("chartPreviousClose")
        if isinstance(meta.get("regularMarketPrice"), (int, float))
        and isinstance(meta.get("chartPreviousClose"), (int, float))
        else None,
        "percent_change": ((meta.get("regularMarketPrice") - meta.get("chartPreviousClose")) / meta.get("chartPreviousClose") * 100.0)
        if isinstance(meta.get("regularMarketPrice"), (int, float))
        and isinstance(meta.get("chartPreviousClose"), (int, float))
        and meta.get("chartPreviousClose") not in (0, 0.0)
        else None,
        "currency": meta.get("currency"),
        "source": "Yahoo Finance",
        "timestamp": _to_iso(market_time) if isinstance(market_time, int) else None,
    }


def fetch_quotes(symbols: list[str], timeout_seconds: int, retries: int, ssl_context: ssl.SSLContext) -> tuple[list[JsonDict], list[str]]:
    quotes_by_symbol: dict[str, JsonDict] = {}
    errors: list[str] = []
    if not symbols:
        return [], errors

    url = "https://query1.finance.yahoo.com/v7/finance/quote?" + urllib.parse.urlencode({"symbols": ",".join(symbols)})
    primary_error: Exception | None = None
    try:
        payload = json.loads(_http_get(url, timeout_seconds=timeout_seconds, retries=retries, ssl_context=ssl_context))
        for quote in payload.get("quoteResponse", {}).get("result", []):
            symbol = quote.get("symbol")
            if not symbol:
                continue
            quotes_by_symbol[str(symbol)] = {
                "symbol": symbol,
                "shortName": quote.get("shortName"),
                "price": quote.get("regularMarketPrice"),
                "change": quote.get("regularMarketChange"),
                "percent_change": quote.get("regularMarketChangePercent"),
                "currency": quote.get("currency"),
                "source": "Yahoo Finance",
                "timestamp": _to_iso(quote.get("regularMarketTime")),
            }
    except Exception as exc:
        primary_error = exc

    missing_symbols = [symbol for symbol in symbols if symbol not in quotes_by_symbol]
    if missing_symbols:
        for symbol in missing_symbols:
            try:
                quotes_by_symbol[symbol] = _fetch_quote_from_chart(
                    symbol,
                    timeout_seconds=timeout_seconds,
                    retries=retries,
                    ssl_context=ssl_context,
                )
            except Exception as exc:
                errors.append(f"Quote fallback failed for {symbol}: {exc}")

    if primary_error is not None and not quotes_by_symbol:
        errors.append(f"Quote fetch failed: {primary_error}")

    quotes = [quotes_by_symbol[symbol] for symbol in symbols if symbol in quotes_by_symbol]
    return quotes, errors


def fetch_news(
    query: str,
    count: int,
    timeout_seconds: int,
    retries: int,
    ssl_context: ssl.SSLContext,
) -> tuple[list[JsonDict], list[str]]:
    news_items: list[JsonDict] = []
    errors: list[str] = []
    if not query:
        return news_items, errors

    params = {
        "q": query,
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
    }
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(params)
    try:
        feed = ET.fromstring(_http_get(url, timeout_seconds=timeout_seconds, retries=retries, ssl_context=ssl_context))
        channel = feed.find("channel")
        if channel is None:
            raise ValueError("RSS channel not found")
        for item in channel.findall("item")[:count]:
            news_items.append(
                {
                    "title": (item.findtext("title") or "").strip(),
                    "link": (item.findtext("link") or "").strip(),
                    "published": _parse_pub_date(item.findtext("pubDate")),
                    "source": (item.findtext("{http://news.google.com}source") or "").strip(),
                }
            )
    except Exception as exc:
        errors.append(f"News fetch failed: {exc}")
    return news_items, errors


def build_quality(symbols: list[str], quotes: list[JsonDict], news: list[JsonDict], errors: list[str], fetched_at: str) -> JsonDict:
    now_utc = _parse_iso(fetched_at) or dt.datetime.now(tz=dt.timezone.utc)
    unique_symbols = sorted({symbol for symbol in symbols if symbol})
    quote_symbols = {str(item.get("symbol")) for item in quotes if item.get("symbol")}

    quote_coverage = (len(quote_symbols) / len(unique_symbols)) if unique_symbols else 1.0
    freshest_quote_age = min(
        (age for age in (_age_minutes(now_utc, item.get("timestamp")) for item in quotes) if age is not None),
        default=None,
    )
    freshest_news_age = min(
        (age for age in (_age_minutes(now_utc, item.get("published")) for item in news) if age is not None),
        default=None,
    )

    freshness_bonus = 0.0
    if freshest_quote_age is not None and freshest_quote_age <= 30:
        freshness_bonus += 0.15
    elif freshest_quote_age is not None and freshest_quote_age <= 120:
        freshness_bonus += 0.08

    if freshest_news_age is not None and freshest_news_age <= 120:
        freshness_bonus += 0.1
    elif freshest_news_age is not None and freshest_news_age <= 360:
        freshness_bonus += 0.05

    news_bonus = min(len(news), 5) * 0.03
    error_penalty = min(len(errors), 5) * 0.08

    score = max(0.0, min(1.0, (quote_coverage * 0.6) + freshness_bonus + news_bonus - error_penalty))
    if score >= 0.8:
        status = "high"
    elif score >= 0.5:
        status = "medium"
    else:
        status = "low"

    return {
        "score": round(score, 3),
        "status": status,
        "quote_coverage": round(quote_coverage, 3),
        "news_count": len(news),
        "freshest_quote_age_minutes": round(freshest_quote_age, 2) if freshest_quote_age is not None else None,
        "freshest_news_age_minutes": round(freshest_news_age, 2) if freshest_news_age is not None else None,
        "error_count": len(errors),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch latest market/news context for Codex harness.")
    _ = parser.add_argument(
        "--symbols",
        default="^KS11,^KS200,KRW=X,CL=F,SOXX",
        help="Comma-separated list of Yahoo Finance symbols to fetch.",
    )
    _ = parser.add_argument(
        "--news-query",
        default="Korea stock market",
        help="Google News query string for related headlines.",
    )
    _ = parser.add_argument(
        "--news-count",
        type=int,
        default=5,
        help="Number of news headlines to include.",
    )
    _ = parser.add_argument(
        "--timeout",
        type=int,
        default=DEFAULT_TIMEOUT_SECONDS,
        help="HTTP timeout in seconds for each external call.",
    )
    _ = parser.add_argument(
        "--retries",
        type=int,
        default=DEFAULT_RETRIES,
        help="Retry count for failed external calls.",
    )
    _ = parser.add_argument(
        "--output",
        help="Optional path to store the JSON payload. If omitted, prints to stdout.",
    )
    _ = parser.add_argument(
        "--ca-bundle",
        default="",
        help="Optional CA bundle path for TLS verification. Defaults to SSL_CERT_FILE, then certifi if available.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    symbols_raw = str(args.symbols)
    news_query = str(args.news_query)
    news_count = int(args.news_count)
    timeout_seconds = int(args.timeout)
    retries = int(args.retries)
    output_path = str(args.output) if args.output else ""
    ca_bundle = str(args.ca_bundle).strip() or None

    symbols = sorted({sym.strip() for sym in symbols_raw.split(",") if sym.strip()})
    ssl_context = _build_ssl_context(ca_bundle)

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        quotes_future = executor.submit(fetch_quotes, symbols, timeout_seconds, retries, ssl_context)
        news_future = executor.submit(fetch_news, news_query, news_count, timeout_seconds, retries, ssl_context)
        quotes, quote_errors = quotes_future.result()
        news, news_errors = news_future.result()

    fetched_at = dt.datetime.now(tz=dt.timezone.utc).isoformat().replace("+00:00", "Z")
    errors = quote_errors + news_errors
    quality = build_quality(symbols, quotes, news, errors, fetched_at)

    payload = {
        "fetched_at": fetched_at,
        "symbols": symbols,
        "news_query": news_query,
        "quotes": quotes,
        "news": news,
        "quality": quality,
        "errors": errors,
    }

    json_output = json.dumps(payload, indent=2, ensure_ascii=False)
    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json_output + "\n", encoding="utf-8")
        print(f"Wrote snapshot to {path}")
    else:
        print(json_output)

    if quotes or news:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
