

import os
import re
import csv
import json
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup, NavigableString, Tag

BASE_URL = "https://www.ntc.net.np"
BASE_DOMAIN = "ntc.net.np"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MAX_PAGES = 80
CRAWL_DELAY = 1.2

SEED_PATHS = [
    "/", "/notices", "/notice", "/packages", "/tariff",
    "/services", "/offers", "/news", "/about", "/contact",
    "/broadband", "/gsm", "/fiber", "/prepaid", "/postpaid",
]

REMOVE_TAGS = {
    "img", "video", "audio", "source", "track", "iframe",
    "script", "style", "noscript", "svg", "canvas", "picture",
}

SKIP_EXT = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp", ".ico", ".svg",
    ".mp4", ".avi", ".mov", ".webm", ".mp3", ".wav",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx",
    ".zip", ".rar", ".exe", ".apk",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
CSV_FIELDS = ["page_url", "page_title",
              "category", "title", "date", "link", "details"]


def clean(t): return re.sub(r"\s+", " ", t or "").strip()


def is_internal(u): return not urlparse(
    u).netloc or BASE_DOMAIN in urlparse(u).netloc


def is_media(u): return any(urlparse(u).path.lower().split("?")
                            [0].endswith(e) for e in SKIP_EXT)


def normalise(u): return urlparse(
    urljoin(BASE_URL, u))._replace(fragment="").geturl()


def fetch(url, session):
    try:
        r = session.get(url, headers=HEADERS, timeout=20)
        r.raise_for_status()
        r.encoding = r.apparent_encoding or "utf-8"
        return r.text
    except requests.RequestException as e:
        print(f"  [SKIP] {url} -> {e}")
        return None


def dom_tree(node, depth=0):
    if depth > 8 or not isinstance(node, Tag) or node.name in REMOVE_TAGS:
        return []
    attrs = {}
    for k in ("id", "class", "href"):
        v = node.get(k)
        if v:
            attrs[k] = (" ".join(v) if isinstance(v, list) else v)[:60]
    attr_str = " ".join(f'{k}="{v}"' for k, v in attrs.items())
    pad = "  " * depth
    text = clean(" ".join(str(c)
                 for c in node.children if isinstance(c, NavigableString)))
    lines = [f"{pad}<{node.name}{' ' + attr_str if attr_str else ''}>"]
    if text:
        lines.append(
            f"{pad}  >> {text[:100]}{'...' if len(text) > 100 else ''}")
    for child in node.children:
        lines.extend(dom_tree(child, depth + 1))
    lines.append(f"{pad}</{node.name}>")
    return lines


def row(page_url, page_title, category, title, date="", link="", details=""):
    return {"page_url": page_url, "page_title": page_title, "category": category,
            "title": title[:180], "date": date, "link": link, "details": details}


def extract(soup, url, title):
    data, new_links = [], []
    NOTICE_KW = ["notice", "news", "alert",
                 "announcement", "bulletin", "circular", "update"]
    CARD_KW = ["package", "plan", "tariff", "offer",
               "price", "service", "rate", "bundle"]

    for m in soup.find_all("meta"):
        name, content = m.get("name") or m.get(
            "property", ""), m.get("content", "")
        if name and content and name.lower() not in ("viewport", "charset"):
            data.append(row(url, title, "Meta", name, details=clean(content)))

    for tag in soup.find_all(["h1", "h2", "h3", "h4"]):
        if t := clean(tag.get_text()):
            data.append(row(url, title, tag.name.upper(), t, details=t))

    for p in soup.find_all("p"):
        if t := clean(p.get_text()):
            if len(t) > 20:
                data.append(row(url, title, "Paragraph", t[:120], details=t))

    for kw in NOTICE_KW:
        for el in soup.find_all(["div", "li", "article", "section"]):
            if kw in " ".join(el.get("class", [])).lower():
                t = clean(el.get_text())
                if not t:
                    continue
                a = el.find("a", href=True)
                lnk = normalise(a["href"]) if a and not is_media(
                    normalise(a["href"])) else ""
                dm = re.search(
                    r"\b(\d{4}[-/]\d{2}[-/]\d{2}|\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\b", t)
                data.append(row(url, title, "Notice/News",
                            t[:180], dm.group(0) if dm else "", lnk, t))

    for kw in CARD_KW:
        for el in soup.find_all(["div", "section", "article", "li"]):
            if kw in " ".join(el.get("class", [])).lower():
                t = clean(el.get_text())
                if len(t) < 15:
                    continue
                a = el.find("a", href=True)
                lnk = normalise(a["href"]) if a and not is_media(
                    normalise(a["href"])) else ""
                data.append(row(url, title, "Package/Offer",
                            t[:180], link=lnk, details=t))

    for table in soup.find_all("table"):
        hdrs = [clean(th.get_text()) for th in table.find_all("th")]
        cap = clean(table.find("caption").get_text()
                    ) if table.find("caption") else ""
        for tr in table.find_all("tr"):
            cells = [clean(td.get_text()) for td in tr.find_all("td")]
            if not cells:
                continue
            det = json.dumps(dict(zip(hdrs, cells)),
                             ensure_ascii=False) if hdrs else " | ".join(cells)
            data.append(row(url, title, "Table", cap or cells[0], details=det))

    for ul in soup.find_all(["ul", "ol"]):
        items = [clean(li.get_text()) for li in ul.find_all(
            "li", recursive=False) if clean(li.get_text())]
        if items:
            data.append(
                row(url, title, "List", items[0][:180], details=" | ".join(items)))

    for a in soup.find_all("a", href=True):
        raw = a["href"].strip()
        if not raw or raw.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        full = normalise(raw)
        if is_media(full):
            continue
        t = clean(a.get_text())
        if t:
            data.append(row(url, title, "Link", t, link=full))
        if is_internal(full):
            new_links.append(full)

    return data, new_links


def scrape():
    session = requests.Session()
    visited, queue, seen_q = set(), [normalise(p) for p in SEED_PATHS], set()
    seen_q.update(queue)
    all_data, all_dom = [], [
        f"NTC Nepal DOM Tree | Generated: {datetime.now()}\n"]

    while queue and len(visited) < MAX_PAGES:
        url = queue.pop(0)
        if url in visited:
            continue
        visited.add(url)

        print(f"[{len(visited):>3}] {url}")
        html = fetch(url, session)
        if not html:
            continue

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup.find_all(REMOVE_TAGS):
            tag.decompose()

        page_title = clean(soup.find("title").get_text()
                           ) if soup.find("title") else "Unknown"
        data, new_links = extract(soup, url, page_title)
        all_data.extend(data)

        all_dom += ["", "="*70,
                    f"  PAGE : {page_title}", f"  URL  : {url}", "="*70]
        all_dom += dom_tree(soup.body or soup)

        for lnk in new_links:
            if lnk not in seen_q and lnk not in visited:
                if not any(urlparse(lnk).path.lower().endswith(e) for e in SKIP_EXT):
                    queue.append(lnk)
                    seen_q.add(lnk)

        print(f"       -> {len(data)} rows, {len(queue)} in queue")
        time.sleep(CRAWL_DELAY)

    seen, unique = set(), []
    for r in all_data:
        k = (r["category"], r["title"], r["page_url"])
        if k not in seen:
            seen.add(k)
            unique.append(r)

    dom_path = os.path.join(SCRIPT_DIR, "ntc_dom_tree.txt")
    csv_path = os.path.join(SCRIPT_DIR, "ntc_data.csv")

    with open(dom_path, "w", encoding="utf-8") as f:
        f.write("\n".join(all_dom))
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(unique)

    print(f"\nPages: {len(visited)} | Rows: {len(unique):,}")
    print(f"DOM  : {dom_path}")
    print(f"CSV  : {csv_path}")


if __name__ == "__main__":
    scrape()
