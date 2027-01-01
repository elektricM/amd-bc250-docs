"""Refresh the popularity numbers in docs/community/cases-data.json.

Reads the public counters of every case that links to Printables, MakerWorld or
GitHub and writes them to the "stats" field together with today's date. It also
fills in "licence", and "published" for Printables and MakerWorld, when they are
missing.

Thingiverse, Cults3D, Reddit, Etsy and eBay do not let scripts read their
counters, so those listings get no numbers. If a listing cannot be read, the old
numbers and their old date are kept.

Usage: python3 .github/update_case_stats.py   (standard library only)
Set GITHUB_TOKEN to raise the GitHub rate limit.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

PATH = "docs/community/cases-data.json"
TODAY = datetime.date.today().isoformat()
AGENT = "Mozilla/5.0 (compatible; bc250-docs-catalogue)"
PRINTABLES_QUERY = (
    "query P($i:ID!){ print(id:$i){ downloadCount likesCount makesCount"
    " firstPublish datePublished license{name} } }"
)


def get(url, body=None, headers=None):
    head = {"User-Agent": AGENT, "Content-Type": "application/json", **(headers or {})}
    data = json.dumps(body).encode() if body else None
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, data=data, headers=head)
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except (OSError, ValueError) as error:
            last = error
            time.sleep(2 * (attempt + 1))
    raise last


def licence_name(text):
    """Shorten the licence names used by Printables and MakerWorld."""
    if not text:
        return None
    low = text.lower()
    if "public domain" in low or low == "cc0":
        return "CC0"
    if low.startswith("creative commons"):
        parts = ["BY"]
        parts += ["NC"] if "noncommercial" in low else []
        parts += ["ND"] if "noderivatives" in low else []
        parts += ["SA"] if "share alike" in low else []
        return "CC " + "-".join(parts)
    return "CC " + text if re.fullmatch(r"BY(-NC)?(-ND|-SA)?", text) else text


def printables(url):
    number = re.search(r"/model/(\d+)", url).group(1)
    reply = get("https://api.printables.com/graphql/", {"query": PRINTABLES_QUERY, "variables": {"i": number}})
    found = reply["data"]["print"]
    numbers = {"downloads": found["downloadCount"], "likes": found["likesCount"], "makes": found["makesCount"]}
    # datePublished moves when the listing is updated, firstPublish does not
    date = (found["firstPublish"] or found["datePublished"])[:10]
    return numbers, date, licence_name((found["license"] or {}).get("name"))


def makerworld(url):
    number = re.search(r"/models/(\d+)", url).group(1)
    found = get("https://makerworld.com/api/v1/design-service/design/" + number)
    numbers = {"downloads": found["downloadCount"], "likes": found["likeCount"], "prints": found["printCount"]}
    return numbers, found["createTime"][:10], licence_name(found["license"])


def github(url):
    owner, repo = re.search(r"github\.com/([^/]+)/([^/#?]+)", url).groups()
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Authorization": "Bearer " + token} if token else {}
    found = get(f"https://api.github.com/repos/{owner}/{repo}", headers=headers)
    spdx = (found["license"] or {}).get("spdx_id")
    # A repository can be older than the case in it, so it gives no date
    return {"stars": found["stargazers_count"]}, None, None if spdx == "NOASSERTION" else spdx


READERS = {"printables": printables, "makerworld": makerworld, "github": github}


def update(case):
    fresh, dates, licences, problems = {}, [], [], []
    for site, read in READERS.items():
        url = case["links"].get(site)
        if not url:
            continue
        try:
            numbers, date, licence = read(url)
        except Exception as error:  # one dead listing must not stop the others
            problems.append(f"{case['id']}: {site}: {error}")
            continue
        fresh[site] = {key: value for key, value in numbers.items() if value is not None}
        if date:
            dates.append(date)
        if licence and licence not in licences:
            licences.append(licence)
    if fresh and not problems:
        # Sites this script cannot read keep their numbers and the day those were read
        old = case.get("stats", {})
        kept = {site: {"date": old["date"], **numbers} for site, numbers in old.items() if site != "date" and site not in fresh}
        case["stats"] = {"date": TODAY, **fresh, **kept}
    if dates and not case.get("published"):
        case["published"] = min(dates)
    if licences and not case.get("licence"):
        case["licence"] = " / ".join(licences)
    return problems


def main():
    with open(PATH, encoding="utf-8") as file:
        cases = json.load(file)
    with ThreadPoolExecutor(6) as pool:
        problems = [line for lines in pool.map(update, cases) for line in lines]
    with open(PATH, "w", encoding="utf-8") as file:
        json.dump(cases, file, indent=2)
        file.write("\n")
    print(f"{sum('stats' in case for case in cases)} of {len(cases)} cases have numbers")
    for line in problems:
        print("could not read", line, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
