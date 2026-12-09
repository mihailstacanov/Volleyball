"""Mark the common successful league check without changing team data dates."""

import argparse
from datetime import datetime
from pathlib import Path
import re
from zoneinfo import ZoneInfo


PAGES = ("index.html", "team2.html")
LABEL = re.compile(r'(<div class="stamp" id="league-check-stamp">Zuletzt geprüft: )([^<]+)(</div>)')
FORMAT = "%d.%m.%Y · %H:%M Uhr"


def stamp_from(html):
    matches = LABEL.findall(html)
    if len(matches) != 1:
        raise ValueError("Expected exactly one shared league check label per page")
    stamp = matches[0][1]
    datetime.strptime(stamp, FORMAT)
    return stamp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate the two saved stamps")
    args = parser.parse_args()
    pages = [Path(name) for name in PAGES]
    originals = [page.read_bytes().decode("utf-8") for page in pages]
    stamps = [stamp_from(html) for html in originals]
    if len(set(stamps)) != 1:
        raise SystemExit("Last successful league check differs between pages")
    if args.check:
        print(f"Both league check labels agree: {stamps[0]}")
        return
    stamp = datetime.now(ZoneInfo("Europe/Berlin")).strftime(FORMAT)
    updated_pages = [LABEL.sub(lambda match: match[1] + stamp + match[3], html)
                     for html in originals]
    for page, before, after in zip(pages, originals, updated_pages):
        if before != after:
            page.write_bytes(after.encode("utf-8"))
    print(f"Both leagues successfully checked: {stamp}")


if __name__ == "__main__":
    main()
