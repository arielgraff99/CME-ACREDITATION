# Copyright 2026 Google LLC
# Licensed under the Apache License, Version 2.0
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "polite-http>=0.1.4",
#   "python-dotenv",
# ]
# ///

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import sys
from typing import Any, Sequence
import urllib.parse

import dotenv
from polite_http import http_client

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

BASE_URL = "https://api.openalex.org"
_API_CLIENT = http_client.HttpClient(
    BASE_URL,
    qps=10.0,
    referer="https://github.com/google-deepmind/science-skills/tree/main/literature-search-openalex",
)
PLAN_UPGRADE_ERROR = "Plan upgrade required"
MAX_PER_PAGE = 100
MAX_RETRIES = 5


def _build_url_with_api_key(url: str, api_key: str | None) -> str:
  if not api_key:
    return url
  sep = "&" if "?" in url else "?"
  return f"{url}{sep}{urllib.parse.urlencode({'api_key': api_key})}"


def _is_plan_upgrade_error(error: http_client.HttpError) -> bool:
  return error.status_code == 429 and PLAN_UPGRADE_ERROR.lower() in str(error).lower()


def _retry_delay_secs(attempt: int) -> float:
  delay = min(http_client.DEFAULT_BACKOFF_BASE_SECS * 2**attempt, http_client.DEFAULT_BACKOFF_MAX_SECS)
  return delay + random.uniform(0, http_client.DEFAULT_JITTER_SECS)


def _fetch_api(full_url: str, max_retries: int) -> http_client.HttpResponse:
  attempt = 0
  while True:
    try:
      return _API_CLIENT.fetch(full_url, max_retries=0)
    except http_client.HttpError as e:
      retriable = e.status_code is None or e.status_code in _API_CLIENT.retryable_status_codes
      if not retriable or _is_plan_upgrade_error(e) or attempt >= max_retries:
        raise
      delay = _retry_delay_secs(attempt)
      _API_CLIENT.wait(min_sleep=delay)
      attempt += 1


def fetch_with_retry(url: str, params: dict[str, Any], api_key: str | None = None) -> dict[str, Any]:
  qs = urllib.parse.urlencode(params, doseq=True)
  full_url = f"{url}?{qs}" if qs else url
  if api_key:
    import subprocess, time
    for attempt in range(MAX_RETRIES + 1):
      r = subprocess.run(
          ["curl", "-sS", "--fail-with-body", "-H", f"Authorization: Bearer {api_key}", "-H", "Accept: application/json", full_url],
          capture_output=True,
          text=True,
          timeout=45,
      )
      if r.returncode == 0:
        time.sleep(0.12)
        return json.loads(r.stdout)
      if PLAN_UPGRADE_ERROR.lower() in (r.stdout + r.stderr).lower() or attempt >= MAX_RETRIES:
        raise RuntimeError(f"OpenAlex curl failed (rc={r.returncode}): {(r.stdout or r.stderr)[:400]}")
      time.sleep(_retry_delay_secs(attempt))
  resp = _fetch_api(full_url, MAX_RETRIES)
  return resp.json()


def main(argv: Sequence[str]) -> None:
  dotenv.load_dotenv(os.path.expanduser("~/.env"))
  parser = argparse.ArgumentParser(description="OpenAlex API CLI Utility")
  parser.add_argument("--api-key", type=str, default=os.environ.get("OPENALEX_API_KEY"))
  sub = parser.add_subparsers(dest="command", required=True)
  p_filter = sub.add_parser("filter")
  p_filter.add_argument("entity_type")
  p_filter.add_argument("--search", type=str)
  p_filter.add_argument("--filter", type=str)
  p_filter.add_argument("--sort", type=str)
  p_filter.add_argument("--select", type=str)
  p_filter.add_argument("--per-page", type=int, default=25)
  p_filter.add_argument("--page", type=int, default=1)
  args = parser.parse_args(argv[1:])
  params = {"per_page": max(1, min(args.per_page, MAX_PER_PAGE)), "page": args.page}
  for k in ("search", "filter", "sort", "select"):
    val = getattr(args, k, None)
    if val is not None:
      params[k] = val
  data = fetch_with_retry(f"{BASE_URL}/{args.entity_type}", params, api_key=args.api_key)
  print(json.dumps(data, indent=2))


if __name__ == "__main__":
  main(sys.argv)
