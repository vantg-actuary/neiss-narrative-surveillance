"""Fetch bibliographic metadata for the cited works from Crossref (DOIs) and PubMed (PMIDs).

Every field of references.bib comes from these responses; nothing is typed from memory.
Usage: python fetch_refs.py > refs_raw.json
"""
import json
import sys
import time
import urllib.parse
import urllib.request

DOIS = {
    "nobles2022": "10.1126/sciadv.abm4920", "lall2014": "10.5210/ojphi.v6i1.5069", "walsh2014": "10.5210/ojphi.v6i1.5111",
    "burkom2015": "10.5210/ojphi.v7i1.5675", "won2024": "10.3389/fpubh.2024.1326457", "bhat2017": "10.1609/icwsm.v11i1.14919",
    "sapkota2026": "10.21203/rs.3.rs-11029331/v1", "xiao2024": "10.7189/jogh.14.04174", "omaki2023": "10.1136/ip-2023-044858",
    "pasman2024": "10.1002/jpn3.12333", "nanda2025": "10.1177/10711813251357913", "marucci2017": "10.1016/j.aap.2016.10.014",
    "law2015": "10.5210/ojphi.v7i1.5700", "frye1994": "10.1520/stp12803s", "bh1995": "10.1111/j.2517-6161.1995.tb02031.x",
    "clopper1934": "10.1093/biomet/26.4.404", "mcnemar1947": "10.1007/BF02295996", "kleinberg2002": "10.1145/775047.775061",
    "pierce2017": "10.1007/s40264-016-0491-0", "nobles2019": "10.5210/ojphi.v11i1.9764", "goldberg2020": "10.24251/hicss.2020.127",
    "reimers2019": "10.18653/v1/D19-1410", "friedman2001": "10.1214/aos/1013203451", "breiman2001": "10.1023/A:1010933404324",
    "deerwester1990": "10.1002/(SICI)1097-4571(199009)41:6<391::AID-ASI1>3.0.CO;2-9",
    "hutwagner2003": "10.1007/pl00022319", "fricker2008": "10.1002/sim.3197", "page1954": "10.1093/biomet/41.1-2.100",
    "gummin2017": "10.1080/15563650.2017.1388087",
}
DATACITE = {"wang2020": "10.48550/arXiv.2002.10957"}
PMIDS = {"mmwrscooter2000": "11917925", "mmwrpods2012": "23076090"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "reference metadata check"})
    for k in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            err = repr(e)
            time.sleep(2 + 2 * k)
    return {"_error": err}


out = {}
for key, doi in DOIS.items():
    d = get("https://api.crossref.org/works/" + urllib.parse.quote(doi)).get("message") or {}
    out[key] = {"doi": doi, "title": (d.get("title") or [""])[0], "container": (d.get("container-title") or [""])[0],
                "authors": [(a.get("family", ""), a.get("given", "")) for a in d.get("author", [])],
                "year": ((d.get("issued") or {}).get("date-parts") or [[None]])[0][0], "volume": d.get("volume"),
                "issue": d.get("issue"), "page": d.get("page") or d.get("article-number"), "type": d.get("type"),
                "publisher": d.get("publisher"), "found": bool(d)}
    time.sleep(0.4)
for key, doi in DATACITE.items():
    a = ((get("https://api.datacite.org/dois/" + urllib.parse.quote(doi)).get("data") or {}).get("attributes")) or {}
    out[key] = {"doi": doi, "title": ((a.get("titles") or [{}])[0]).get("title", ""), "container": "arXiv preprint",
                "authors": [(c.get("familyName", ""), c.get("givenName", "")) for c in a.get("creators", [])],
                "year": a.get("publicationYear"), "volume": None, "issue": None, "page": None, "type": "preprint",
                "publisher": a.get("publisher"), "found": bool(a)}
    time.sleep(0.4)
for key, pmid in PMIDS.items():
    d = (get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid).get("result") or {}).get(pmid) or {}
    out[key] = {"pmid": pmid, "title": d.get("title"), "container": d.get("fulljournalname"),
                "authors": [(a.get("name", ""), "") for a in d.get("authors", [])], "year": (d.get("pubdate") or "")[:4],
                "volume": d.get("volume"), "issue": d.get("issue"), "page": d.get("pages"), "found": bool(d)}
    time.sleep(0.4)
json.dump(out, sys.stdout, indent=1)
