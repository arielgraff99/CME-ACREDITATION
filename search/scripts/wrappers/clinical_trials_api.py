# Copyright 2026 Google LLC
# Licensed under the Apache License, Version 2.0
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "polite-http>=0.1.4",
# ]
# ///

import argparse
import json
import sys
import urllib.parse

from polite_http import http_client

BASE_URL = "https://clinicaltrials.gov/api/v2"
_CLIENT = http_client.HttpClient(BASE_URL + "/", qps=1.0)


def main():
  parser = argparse.ArgumentParser(description="ClinicalTrials.gov API v2 CLI")
  sub = parser.add_subparsers(dest="command", required=True)
  p_search = sub.add_parser("search")
  p_search.add_argument("--term")
  p_search.add_argument("--fields")
  p_search.add_argument("--limit", type=int, default=100)
  p_search.add_argument("--count-total", dest="count_total", action="store_true")
  p_search.add_argument("--page-token", dest="page_token")
  p_search.add_argument("--output", required=True)
  args = parser.parse_args()
  params = []
  if args.term:
    params.append(("query.term", args.term))
  if args.fields:
    params.append(("fields", args.fields))
  if args.limit:
    params.append(("pageSize", str(args.limit)))
  if args.count_total:
    params.append(("countTotal", "true"))
  if args.page_token:
    params.append(("pageToken", args.page_token))
  url = f"{BASE_URL}/studies?" + urllib.parse.urlencode(params)
  data = _CLIENT.fetch_json(url)
  with open(args.output, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
  print(f"Success! Data written to: {args.output}")


if __name__ == "__main__":
  main()
