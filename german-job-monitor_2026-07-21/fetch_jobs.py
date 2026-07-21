#!/usr/bin/env python3
"""Live job-count fetcher for the German Job Market Monitor.

For every company we look at its "Career Page" URL, detect which Applicant
Tracking System (ATS) it uses, query that ATS's *public* JSON/XML endpoint,
and count only the open positions located in Germany.

Supported ATS (public, no auth): Greenhouse, Ashby, Lever, Recruitee,
SmartRecruiters, Personio, join.com.

Companies on a custom career site with no queryable API return None — the UI
shows "—" for those. We never guess or fabricate a number: a value is either
an exact live count from the employer's own ATS, or it is absent.
"""
import re, json, ssl, time, random, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE

TIMEOUT = 20
UA = "Mozilla/5.0 (job-monitor; +https://example.local) Python-urllib"

# --- Germany detection -------------------------------------------------------
# A location counts as German only if it names Germany/Deutschland, a known
# German city, or carries an explicit "DE" country code (handled per-provider).
# We deliberately do NOT match a bare "de" token in free text, to avoid false
# positives like "Ile-de-France" (Paris).
_DE_COUNTRY = re.compile(r"\b(germany|deutschland)\b", re.I)
_DE_CITY = re.compile(
    r"\b(berlin|munich|m[uü]nchen|muenchen|hamburg|frankfurt|cologne|k[oö]ln|koeln|"
    r"stuttgart|d[uü]sseldorf|dusseldorf|duesseldorf|leipzig|dresden|hannover|hanover|"
    r"n[uü]rnberg|nuremberg|nuernberg|karlsruhe|mannheim|walldorf|heidelberg|bonn|essen|"
    r"dortmund|bremen|aachen|freiburg|m[uü]nster|muenster|augsburg|ingolstadt|ulm|kiel|"
    r"erlangen|potsdam|wolfsburg|darmstadt|regensburg|jena|ettlingen|montabaur|wiesbaden|"
    r"bielefeld|mainz|braunschweig|chemnitz|halle|magdeburg|freising|garching|"
    r"germany-wide|deutschlandweit|bundesweit)\b",
    re.I,
)


def _is_de(*parts, country_code=None):
    if country_code and str(country_code).strip().upper() in ("DE", "DEU", "GERMANY"):
        return True
    s = " ".join(str(p) for p in parts if p)
    if not s.strip():
        return False
    return bool(_DE_COUNTRY.search(s) or _DE_CITY.search(s))


def _fetch(url, timeout=TIMEOUT, retries=4):
    # Retries transient throttling (429) and gateway hiccups (502/503/504) with
    # exponential backoff + jitter. Other HTTP errors (e.g. 404) raise immediately.
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=_CTX) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504) and attempt < retries - 1:
                time.sleep(min(8, 0.8 * (2 ** attempt)) + random.uniform(0, 0.6))
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < retries - 1:
                time.sleep(0.6 * (2 ** attempt) + random.uniform(0, 0.4))
                continue
            raise


def _json(url, timeout=TIMEOUT):
    return json.loads(_fetch(url, timeout))


# --- Provider handlers: each returns (de_count, global_count) ----------------

def _greenhouse(token, eu=False):
    hosts = (["boards-api.eu.greenhouse.io", "boards-api.greenhouse.io"] if eu
             else ["boards-api.greenhouse.io", "boards-api.eu.greenhouse.io"])
    last = None
    for host in hosts:
        try:
            d = _json(f"https://{host}/v1/boards/{token}/jobs?content=false")
            jobs = d.get("jobs", [])
            de = sum(1 for j in jobs if _is_de((j.get("location") or {}).get("name")))
            return de, len(jobs)
        except Exception as e:
            last = e
    raise last


def _ashby(slug):
    d = _json(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=false")
    jobs = d.get("jobs", [])
    de = 0
    for j in jobs:
        addr = j.get("address") or {}
        cc = ""
        if isinstance(addr, dict):
            cc = (addr.get("postalAddress") or {}).get("addressCountry", "")
        if _is_de(j.get("location"), j.get("secondaryLocations"), country_code=cc):
            de += 1
    return de, len(jobs)


def _lever(slug):
    d = _json(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    de = 0
    for j in d:
        cats = j.get("categories") or {}
        if _is_de(cats.get("location"), cats.get("allLocations"), j.get("country")):
            de += 1
    return de, len(d)


def _recruitee(sub):
    d = _json(f"https://{sub}.recruitee.com/api/offers")
    offers = d.get("offers", [])
    de = 0
    for o in offers:
        if _is_de(o.get("location"), o.get("city"), o.get("country"),
                  country_code=o.get("country_code")):
            de += 1
    return de, len(offers)


def _smartrecruiters(company):
    total_de = total = 0
    offset = 0
    while True:
        d = _json(f"https://api.smartrecruiters.com/v1/companies/{company}/postings"
                  f"?limit=100&offset={offset}")
        content = d.get("content", [])
        if not content:
            break
        for p in content:
            loc = p.get("location") or {}
            if _is_de(loc.get("city"), loc.get("region"), country_code=loc.get("country")):
                total_de += 1
        total = d.get("totalFound", total)
        offset += len(content)
        if offset >= total or len(content) < 100:
            break
    return total_de, total


def _personio(sub, tld):
    xml = None
    last = None
    for t in dict.fromkeys((tld, "com", "de")):
        try:
            xml = _fetch(f"https://{sub}.jobs.personio.{t}/xml")
            break
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 404:      # wrong tld — try the next one
                continue
            raise                  # 401/429/etc. after retries — surface it
        except Exception as e:
            last = e
            continue
    if xml is None:
        raise RuntimeError(f"personio feed unreachable ({last})")
    positions = re.findall(r"<position>(.*?)</position>", xml, re.S)
    de = 0
    for pos in positions:
        offices = re.findall(r"<office>([^<]*)</office>", pos)
        recruiting_city = re.findall(r"<recruitingCategory>[^<]*</recruitingCategory>", pos)
        if any(_is_de(o) for o in offices):
            de += 1
    return de, len(positions)


def _workable(account):
    d = _json(f"https://apply.workable.com/api/v1/widget/accounts/{account}?details=true")
    jobs = d.get("jobs", [])
    de = 0
    for j in jobs:
        locs = j.get("locations") or []
        loc_txt = " ".join(str((l or {}).get("city", "")) + " " + str((l or {}).get("country", ""))
                            for l in locs if isinstance(l, dict))
        if _is_de(j.get("city"), j.get("state"), j.get("location"), loc_txt,
                  country_code="DE" if str(j.get("country", "")).lower() in ("germany", "de") else None):
            de += 1
    return de, len(jobs)


def _join(slug):
    html = _fetch(f"https://join.com/companies/{slug}")
    m = re.search(r'id="__NEXT_DATA__"[^>]*>(\{.*?\})</script>', html, re.S)
    if not m:
        raise RuntimeError("join: no embedded data")
    data = json.loads(m.group(1))
    jobs = []

    def rec(x):
        if isinstance(x, dict):
            if "title" in x and ("workplaceType" in x or "employmentType" in x):
                jobs.append(x)
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)
    rec(data)
    # de-dupe by id
    seen = set(); uniq = []
    for j in jobs:
        k = j.get("id") or id(j)
        if k not in seen:
            seen.add(k); uniq.append(j)
    de = 0
    for j in uniq:
        city = j.get("city") or {}
        country = j.get("country") or {}
        cc = country.get("iso3166") if isinstance(country, dict) else country
        cname = city.get("countryName") if isinstance(city, dict) else None
        ctyname = city.get("cityName") if isinstance(city, dict) else city
        if _is_de(ctyname, cname, country_code=cc):
            de += 1
    return de, len(uniq)


# --- URL -> (provider, args) -------------------------------------------------

def detect(url):
    u = (url or "").strip()
    if not u:
        return None
    low = u.lower()
    m = re.search(r"(job-boards|boards)\.(eu\.)?greenhouse\.io/(?:embed/job_board\?for=)?([a-z0-9_\-]+)", low)
    if m:
        return ("greenhouse", (m.group(3), bool(m.group(2))))
    m = re.search(r"greenhouse\.io/(?:embed/job_board\?for=)?([a-z0-9_\-]+)", low)
    if m:
        return ("greenhouse", (m.group(1), "eu.greenhouse" in low))
    m = re.search(r"jobs\.ashbyhq\.com/([^/?#]+)", u, re.I)
    if m:
        return ("ashby", (m.group(1),))
    m = re.search(r"jobs\.lever\.co/([^/?#]+)", u, re.I)  # case-sensitive slug
    if m:
        return ("lever", (m.group(1),))
    m = re.search(r"https?://([a-z0-9\-]+)\.recruitee\.com", low)
    if m:
        return ("recruitee", (m.group(1),))
    m = re.search(r"(?:careers\.)?smartrecruiters\.com/([^/?#]+)", u, re.I)
    if m:
        return ("smartrecruiters", (m.group(1),))
    m = re.search(r"https?://([a-z0-9\-]+)\.jobs\.personio\.(de|com)", low)
    if m:
        return ("personio", (m.group(1), m.group(2)))
    m = re.search(r"join\.com/companies/([^/?#]+)", u, re.I)
    if m:
        return ("join", (m.group(1),))
    m = re.search(r"(?:apply\.)?workable\.com/([^/?#]+)", u, re.I)
    if m:
        return ("workable", (m.group(1),))
    m = re.search(r"https?://([a-z0-9\-]+)\.workable\.com", low)
    if m:
        return ("workable", (m.group(1),))
    return None


_HANDLERS = {
    "greenhouse": _greenhouse,
    "ashby": _ashby,
    "lever": _lever,
    "recruitee": _recruitee,
    "smartrecruiters": _smartrecruiters,
    "personio": _personio,
    "join": _join,
    "workable": _workable,
}


def resolve(url):
    """Return {'de':int,'global':int,'provider':str,'url':str} or None.

    None means: no supported public API for this company (UI shows '—').
    A dict with de=None means the provider was detected but the fetch failed.
    """
    det = detect(url)
    if not det:
        return None
    provider, args = det
    try:
        de, glob = _HANDLERS[provider](*args)
        return {"de": de, "global": glob, "provider": provider, "url": url.strip()}
    except Exception as e:
        return {"de": None, "global": None, "provider": provider, "url": url.strip(),
                "error": f"{type(e).__name__}: {e}"}


# Providers that rate-limit per-IP across all their subdomains must be fetched
# serially with spacing rather than in the concurrent pool.
_SERIAL = {"personio": 1.6}


def resolve_many(urls, workers=12):
    """Resolve a list of career URLs. Returns {url: result_or_None}.

    Providers in _SERIAL are fetched one-at-a-time with a delay; everything else
    runs concurrently.
    """
    urls = [u for u in dict.fromkeys(urls) if u and detect(u)]
    concurrent, serial = [], []
    for u in urls:
        (serial if detect(u)[0] in _SERIAL else concurrent).append(u)
    out = {}
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(resolve, u): u for u in concurrent}
        for u in serial:
            provider = detect(u)[0]
            out[u] = resolve(u)
            time.sleep(_SERIAL[provider])
        for f in as_completed(futs):
            out[futs[f]] = f.result()
    return out


if __name__ == "__main__":
    import sys
    for u in sys.argv[1:]:
        print(u, "->", resolve(u))
