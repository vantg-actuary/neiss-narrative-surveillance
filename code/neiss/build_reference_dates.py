"""Collect documented reference dates for each hazard in hazards.json.

Three public sources are queried and every raw response is saved, so each date can be traced:
  recall  CPSC recall database (saferproducts.gov REST service): earliest recall matching a query
  fr      Federal Register API, CPSC documents: earliest document matching a term
  pub     PubMed E-utilities: earliest records with the query phrase in the title

Usage: py -3 build_reference_dates.py <hazards.json> <out_dir>
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "neiss-emerging-hazards research script"}


def get_json(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:  # network errors are retried, then reported in the output
            err = repr(e)
            time.sleep(3 * (attempt + 1))
    return {"_error": err}


def recalls(query):
    rows = []
    for field in ("RecallTitle", "RecallDescription"):
        url = "https://www.saferproducts.gov/RestWebServices/Recall?format=json&%s=%s" % (
            field, urllib.parse.quote(query))
        data = get_json(url)
        if isinstance(data, dict):
            rows.append({"source": "recall", "query": query, "date": "", "title": str(data), "ref": url})
            continue
        for d in data:
            rows.append({"source": "recall", "query": "%s [%s]" % (query, field),
                         "date": (d.get("RecallDate") or "")[:10],
                         "title": d.get("Title") or "", "ref": d.get("URL") or str(d.get("RecallNumber"))})
    return rows


def federal_register(term):
    q = urllib.parse.urlencode([
        ("per_page", "20"), ("order", "oldest"), ("conditions[term]", term),
        ("conditions[agencies][]", "consumer-product-safety-commission"),
        ("fields[]", "title"), ("fields[]", "publication_date"), ("fields[]", "type"),
        ("fields[]", "document_number"), ("fields[]", "html_url")])
    data = get_json("https://www.federalregister.gov/api/v1/documents.json?" + q)
    return [{"source": "fr", "query": term, "date": d.get("publication_date") or "",
             "title": "%s (%s)" % (d.get("title"), d.get("type")), "ref": d.get("html_url") or ""}
            for d in data.get("results", [])]


def publications(query):
    """Earliest PubMed records with the query phrase in the title (oldest 15 by publication date)."""
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    term = '"%s"[Title]' % query
    first = get_json(base + "esearch.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "term": term, "retmode": "json", "retmax": "0"}))
    count = int((first.get("esearchresult") or {}).get("count") or 0)
    if not count:
        return []
    time.sleep(0.4)
    # sort=pub_date returns newest first, so the oldest records are the last page
    page = get_json(base + "esearch.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "term": term, "retmode": "json", "sort": "pub_date",
         "retstart": str(max(0, count - 15)), "retmax": "15"}))
    ids = (page.get("esearchresult") or {}).get("idlist") or []
    if not ids:
        return []
    time.sleep(0.4)
    summ = get_json(base + "esummary.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "id": ",".join(ids), "retmode": "json"})).get("result") or {}
    out = []
    for i in ids:
        d = summ.get(i) or {}
        out.append({"source": "pub", "query": "%s (PubMed title, %d hits)" % (query, count),
                    "date": (d.get("sortpubdate") or "")[:10].replace("/", "-"),
                    "title": "%s [%s]" % (d.get("title"), d.get("source")), "ref": "pmid:" + i})
    return out


def main(hazard_file, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    hazards = json.loads(Path(hazard_file).read_text(encoding="utf-8"))["hazards"]
    rows = []
    for h in hazards:
        found = []
        for q in h.get("recall_queries", []):
            found += recalls(q)
            time.sleep(0.5)
        for t in h.get("fr_terms", []):
            found += federal_register(t)
            time.sleep(0.5)
        for q in h.get("pub_queries", []):
            found += publications(q)
            time.sleep(0.5)
        for f in found:
            f.update(hazard=h["id"], name=h["name"])
        rows += found
        print(h["id"], h["name"], len(found), "candidate documents", flush=True)
    rows.sort(key=lambda r: (r["hazard"], r["source"], r["date"] or "9999"))
    with open(out / "reference_candidates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["hazard", "name", "source", "date", "title", "query", "ref"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
