# Copyright 2026 Google LLC
# Licensed under the Apache License, Version 2.0
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "polite-http>=0.1.4",
#   "python-dotenv",
# ]
# ///

import inspect
import json
import os
import sys
import urllib.parse
import xml.etree.ElementTree as ET

import dotenv
from polite_http import http_client

EUTILS_BASE = "https://eutils.ncbi.nlm.nih.gov"
PMC_BIOC_BASE = "https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi/BioC_json"

_EUTILS_CLIENT = None
_PMC_CLIENT = None


def get_eutils_client():
  global _EUTILS_CLIENT
  if _EUTILS_CLIENT is None:
    qps = 10 if os.environ.get("NCBI_API_KEY") else 3
    _EUTILS_CLIENT = http_client.HttpClient(EUTILS_BASE, qps=qps)
  return _EUTILS_CLIENT


def get_pmc_client():
  global _PMC_CLIENT
  if _PMC_CLIENT is None:
    qps = 10 if os.environ.get("NCBI_API_KEY") else 3
    _PMC_CLIENT = http_client.HttpClient(PMC_BIOC_BASE, qps=qps)
  return _PMC_CLIENT


_MAX_JSON_ERROR_SNIPPET_LENGTH = 500


def _env_params():
  params = {}
  email = os.environ.get("USER_EMAIL")
  tool = os.environ.get("NCBI_TOOL")
  api_key = os.environ.get("NCBI_API_KEY")
  if email:
    params["email"] = email
  if tool:
    params["tool"] = tool
  if api_key:
    params["api_key"] = api_key
  return params


def _get(url, params=None, *, raw=False, client=None):
  if client is None:
    client = get_eutils_client()
  if params:
    url = url + "?" + urllib.parse.urlencode(params)
  try:
    if raw:
      return client.fetch_text(url)
    return client.fetch_json(url)
  except http_client.HttpError as e:
    if e.status_code == 404:
      return {"error": "Record not found (HTTP 404).", "endpoint": url.split("?")[0]}
    return {"error": f"HTTP Error {e.status_code or 'Error'}: {str(e)}", "endpoint": url.split("?")[0]}
  except json.JSONDecodeError as e:
    body_snippet = e.doc
    if len(body_snippet) > _MAX_JSON_ERROR_SNIPPET_LENGTH:
      body_snippet = f"{body_snippet[:_MAX_JSON_ERROR_SNIPPET_LENGTH]}..."
    return {"error": f"Failed to parse JSON response. Body: {body_snippet}", "endpoint": url.split("?")[0]}


def _post(url, params):
  params = dict(params)
  api_key = params.pop("api_key", None)
  if api_key:
    url = url + "?" + urllib.parse.urlencode({"api_key": api_key})
  try:
    data_bytes = urllib.parse.urlencode(params).encode("utf-8")
    resp = get_eutils_client().fetch(url, method="POST", data=data_bytes)
    return resp.text
  except http_client.HttpError as e:
    return {"error": f"HTTP Error {e.status_code or 'Error'}", "endpoint": url.split("?")[0]}


def search_pubmed(query: str, max_results: int = 10, sort_by: str = "relevance") -> list[str]:
  params = _env_params() | {"db": "pubmed", "term": query, "retmax": max_results, "sort": sort_by, "retmode": "json"}
  data = _get(f"{EUTILS_BASE}/entrez/eutils/esearch.fcgi", params)
  if isinstance(data, dict) and "error" in data:
    return data
  try:
    return data["esearchresult"]["idlist"]
  except (KeyError, TypeError):
    return {"error": "Unexpected esearch response structure", "endpoint": "esearch.fcgi"}


def _id_params(ids, webenv, query_key):
  if webenv:
    return {"WebEnv": webenv, "query_key": query_key}
  return {"id": ",".join(ids) if isinstance(ids, list) else ids}


def fetch_article_abstracts(pmids: list[str], webenv: str = "", query_key: str = "") -> list[dict]:
  id_p = _id_params(pmids, webenv, query_key)
  params = _env_params() | id_p | {"db": "pubmed", "rettype": "abstract", "retmode": "xml"}
  xml_data = _get(f"{EUTILS_BASE}/entrez/eutils/efetch.fcgi", params, raw=True)
  if isinstance(xml_data, dict) and "error" in xml_data:
    return xml_data
  try:
    root = ET.fromstring(xml_data)
  except ET.ParseError:
    return {"error": "Failed to parse efetch XML", "endpoint": "efetch.fcgi"}
  results = []
  for article in root.iter("PubmedArticle"):
    pmid_elem = article.find(".//PMID")
    if pmid_elem is None:
      continue
    art = article.find(".//Article")
    if art is None:
      continue
    authors = []
    for author in art.findall(".//AuthorList/Author"):
      last = author.findtext("LastName") or ""
      init = author.findtext("Initials") or ""
      name = f"{last} {init}".strip() if last else author.findtext("CollectiveName") or ""
      if name:
        authors.append(name)
    abstract_parts = []
    for at in art.findall(".//Abstract/AbstractText"):
      label = at.get("Label")
      text = "".join(at.itertext())
      abstract_parts.append(f"{label}: {text}" if label else text)
    abstract = "\n".join(abstract_parts) if abstract_parts else None
    doi = None
    for eid in art.findall("ELocationID"):
      if eid.get("EIdType") == "doi":
        doi = eid.text
        break
    journal_elem = art.find(".//Journal")
    journal = None
    pubdate = None
    if journal_elem is not None:
      journal = journal_elem.findtext("Title")
      pd = journal_elem.find(".//PubDate")
      if pd is not None:
        year = pd.findtext("Year") or ""
        month = pd.findtext("Month") or ""
        day = pd.findtext("Day") or ""
        medline = pd.findtext("MedlineDate") or ""
        pubdate = f"{year} {month} {day}".strip() if year else medline
    results.append({
        "pmid": pmid_elem.text,
        "title": "".join(art.find("ArticleTitle").itertext()) if art.find("ArticleTitle") is not None else None,
        "authors": authors,
        "journal": journal,
        "pubdate": pubdate,
        "doi": doi,
        "abstract": abstract,
    })
  return results


def global_database_discovery(query: str) -> dict[str, int]:
  params = _env_params() | {"term": query, "retmode": "xml"}
  data = _get(f"{EUTILS_BASE}/gquery", params, raw=True)
  if isinstance(data, dict) and "error" in data:
    return data
  try:
    root = ET.fromstring(data)
    result = {}
    for item in root.iter("ResultItem"):
      db_name = item.findtext("DbName")
      count = item.findtext("Count")
      if db_name and count:
        try:
          result[db_name] = int(count)
        except ValueError:
          result[db_name] = count
    return result
  except ET.ParseError:
    return {"error": "Failed to parse egquery XML", "endpoint": "egquery.fcgi"}


def cache_results_history(pmids: list[str]) -> dict[str, str]:
  params = _env_params() | {"db": "pubmed", "id": ",".join(pmids)}
  data = _post(f"{EUTILS_BASE}/entrez/eutils/epost.fcgi", params)
  if isinstance(data, dict) and "error" in data:
    return data
  try:
    root = ET.fromstring(data)
    return {"webenv": root.findtext(".//WebEnv") or "", "query_key": root.findtext(".//QueryKey") or ""}
  except ET.ParseError:
    return {"error": "Failed to parse epost XML", "endpoint": "epost.fcgi"}


FUNCTIONS = {
    fn.__name__: fn
    for fn in [search_pubmed, fetch_article_abstracts, global_database_discovery, cache_results_history]
}


def _is_list_type(annotation):
  return getattr(annotation, "__origin__", None) is list


def _coerce_arg(value: str, annotation):
  if _is_list_type(annotation):
    return value.split(",")
  if annotation is int:
    return int(value)
  return value


def main():
  dotenv.load_dotenv(os.path.expanduser("~/.env"))
  if len(sys.argv) < 3:
    print("Usage: pubmed_api.py <output_file> <func> [--flag val]")
    sys.exit(1)
  output_file = sys.argv[1]
  func_name = sys.argv[2]
  if func_name not in FUNCTIONS:
    print(f"Error: Unknown function: {func_name}")
    sys.exit(1)
  if os.path.exists(output_file):
    print(f"Error: Output file {output_file} already exists")
    sys.exit(1)
  fn = FUNCTIONS[func_name]
  sig = inspect.signature(fn)
  positional, flags = [], {}
  raw_args = sys.argv[3:]
  i = 0
  while i < len(raw_args):
    if raw_args[i].startswith("--"):
      key = raw_args[i][2:]
      flags[key] = raw_args[i + 1]
      i += 2
    else:
      positional.append(raw_args[i])
      i += 1
  kwargs = {}
  pos_idx = 0
  for name, param in sig.parameters.items():
    if name in flags:
      kwargs[name] = _coerce_arg(flags[name], param.annotation)
    elif pos_idx < len(positional):
      kwargs[name] = _coerce_arg(positional[pos_idx], param.annotation)
      pos_idx += 1
    elif param.default is not inspect.Parameter.empty:
      kwargs[name] = param.default
    else:
      print(f"Error: Missing required argument: {name}")
      sys.exit(1)
  result = fn(**kwargs)
  if isinstance(result, dict) and "error" in result:
    print(f"API error: {result['error']}")
    sys.exit(1)
  with open(output_file, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
    print(file=f)
  if isinstance(result, list):
    print(f"API call OK: {len(result)} results json written to {output_file}")
  else:
    print(f"API call OK: result json written to {output_file}")


if __name__ == "__main__":
  main()
