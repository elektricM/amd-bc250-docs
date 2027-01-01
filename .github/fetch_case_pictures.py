"""Copy the case pictures to docs/assets/cases/, so the page loads nothing from other sites.

Reads "thumbnail" and "pictures" of every case in docs/community/cases-data.json.
Every picture becomes a WebP file named after the case id and its web address, so a
new address gives a new file. Pictures already there are not fetched again, and
files that no case uses any more are deleted.

Usage: python3 .github/fetch_case_pictures.py   (needs Pillow: pip install pillow)
"""
import io
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
from cases import DATA, PICTURES, SMALL, picture_name, pictures_of  # noqa: E402

LARGE = 640
AGENT = "Mozilla/5.0 (compatible; bc250-docs-catalogue)"


def fetch(url):
    # MakerWorld scales on request: ask for a little more than is kept
    url = re.sub(r"(x-oss-process=image/resize,w_)\d+", r"\g<1>800", url)
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "image/*"})
    with urllib.request.urlopen(request, timeout=40) as response:
        picture = ImageOps.exif_transpose(Image.open(io.BytesIO(response.read())))
    return picture.convert("RGBA" if picture.has_transparency_data else "RGB")


def save(picture, path, width):
    picture = picture.copy()
    picture.thumbnail((width, width))
    picture.save(path, "WEBP", quality=72, method=6)


def copy_all(jobs, problems):
    """One site, one picture at a time."""
    for case_id, url, files in jobs:
        try:
            picture = fetch(url)
        except Exception as error:  # one dead picture must not stop the others
            problems.append(f"{case_id}: {urlsplit(url).netloc}: {error}")
        else:
            for file, width in files.items():
                save(picture, PICTURES / file, width)
        time.sleep(0.7)


def main():
    PICTURES.mkdir(parents=True, exist_ok=True)
    wanted, problems, by_site = set(), [], {}
    for case in json.loads(DATA.read_text(encoding="utf-8")):
        for url in pictures_of(case):
            name = picture_name(case, url)
            files = {name + ".webp": LARGE}
            if url == case.get("thumbnail"):
                files[f"{name}-{SMALL}.webp"] = SMALL
            wanted.update(files)
            if not all((PICTURES / file).exists() for file in files):
                by_site.setdefault(urlsplit(url).netloc, []).append((case["id"], url, files))
    with ThreadPoolExecutor(max(len(by_site), 1)) as pool:
        list(pool.map(lambda jobs: copy_all(jobs, problems), by_site.values()))
    for file in PICTURES.glob("*.webp"):
        if file.name not in wanted:
            file.unlink()
    have = list(PICTURES.glob("*.webp"))
    print(f"{len(have)} files, {sum(file.stat().st_size for file in have) / 1e6:.1f} MB")
    for line in problems:
        print("could not fetch", line, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
