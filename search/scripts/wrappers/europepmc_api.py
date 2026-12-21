# Copyright 2026 Google LLC
# Licensed under the Apache License, Version 2.0
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "polite-http>=0.1.4",
# ]
# ///

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse

from polite_http import http_client

_API_BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
_API_CLIENT = http_client.HttpClient(
    _API_BASE,
    qps=1.0,
    referer="https://github.com/google-deepmind/science-skills/tree/main/literature-search-europepmc",
)


def write_output(data, output_file):
  with open(output_file, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
  print(f"Success! Data written to: {output_file}")


def search(query, max_results=10, result_type="core", cursor="*", sort=""):
  if "OPEN_ACCESS:" not in query.upper():
    query = f"({query}) AND OPEN_ACCESS:y"
  params = {
      "query": query,
      "format": "json",
      "resultType": result_type,
      "pageSize": min(max_results, 1000),
      "cursorMark": cursor,
  }
  if sort:
    params["sort"] = sort
  url = f"search?{urllib.parse.urlencode(params)}"
  data = _API_CLIENT.fetch_json(url)
  results = data.get("resultList", {}).get("result", [])
  hit_count = data.get("hitCount", 0)
  next_cursor = data.get("nextCursorMark", "")
  return {
      "hitCount": hit_count,
      "nextCursorMark": next_cursor if next_cursor != cursor else "",
      "results": results[:max_results],
  }


def main():
  parser = argparse.ArgumentParser(description="Europe PMC API CLI")
  sub = parser.add_subparsers(dest="command", required=True)
  p_search = sub.add_parser("search")
  p_search.add_argument("query")
  p_search.add_argument("--max_results", type=int, default=10)
  p_search.add_argument("--result_type", default="core", choices=["core", "lite"])
  p_search.add_argument("--cursor", default="*")
  p_search.add_argument("--sort", default="")
  p_search.add_argument("--output", required=True)
  args = parser.parse_args()
  result = search(args.query, args.max_results, args.result_type, args.cursor, args.sort)
  write_output(result, args.output)
  print(f"{len(result['results'])} of {result['hitCount']} result(s).", file=sys.stderr)
  if result["nextCursorMark"]:
    print(f"Next cursor: {result['nextCursorMark']}", file=sys.stderr)


if __name__ == "__main__":
  main()
