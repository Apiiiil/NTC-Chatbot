import os
import re
import csv
import time
import hashlib
import logging
from collections import deque
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup, NavigableString

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s")
log = logging.getLogger(__name__)

BASE_URL = "https://www.ntc.net.np"
BASE_DOMAIN = "ntc.net.np"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(OUT_DIR, "ntc_chatbot.csv")
MAX_PAGES = 120
DELAY = 1.0

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

SEEDS = [
    "/", "/about", "/about-us", "/introduction", "/history",
    "/board-of-directors", "/management-team", "/chairman", "/managing-director",
    "/organization", "/organogram", "/profile",
    "/notices", "/notice", "/news", "/press-release",
    "/services", "/service",
    "/products", "/product",
    "/packages", "/package",
    "/tariff", "/tariffs",
    "/broadband", "/fiber", "/fiber-to-home", "/ftth",
    "/gsm", "/cdma", "/pstn",
    "/prepaid", "/postpaid",
    "/data", "/data-plans", "/internet",
    "/sms", "/vas", "/value-added-services",
    "/offers", "/offer",
    "/contact", "/contact-us",
    "/download", "/downloads",
    "/tender", "/tenders",
    "/careers", "/vacancy",
    "/faq", "/faqs",
    "/coverage", "/network-coverage",
    "/roaming", "/international-roaming",
    "/recharge", "/ntc-recharge",
    "/complaints", "/grievance",
]

SKIP_EXT = {
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".ico", ".svg", ".tiff",
    ".mp4", ".avi", ".mov", ".wmv", ".flv", ".webm", ".mkv", ".mp3", ".wav", ".ogg",
    ".zip", ".rar", ".tar", ".gz", ".exe", ".msi", ".apk", ".dmg",
}

STRIP_TAGS = {
    "script", "style", "noscript", "iframe", "svg", "canvas",
    "img", "video", "audio", "source", "track", "picture", "figure", "map", "area",
    "header", "footer", "nav",
}

SKIP_URL_PATTERNS = [
    r"/wp-content/", r"/wp-includes/", r"\.php\?", r"/feed/",
    r"/tag/", r"/page/\d+", r"javascript:", r"mailto:", r"tel:",
    r"#", r"/cdn-cgi/",
]

CSV_FIELDS = [
    "url", "page_title", "section",
    "content_type", "question", "answer",
    "raw_text", "links_on_page",
]


def clean(t):
    return re.sub(r"\s+", " ", str(t or "")).strip()


def norm(url):
    p = urlparse(urljoin(BASE_URL, url))
    return p._replace(fragment="", query=p.query).geturl()


def is_internal(url):
    netloc = urlparse(url).netloc
    return not netloc or BASE_DOMAIN in netloc


def is_skippable(url):
    path = urlparse(url).path.lower()
    if any(path.endswith(e) for e in SKIP_EXT):
        return True
    if any(re.search(p, url, re.I) for p in SKIP_URL_PATTERNS):
        return True
    return False


def fingerprint(text):
    return hashlib.md5(text.encode()).hexdigest()


def fetch(url, session):
    try:
        r = session.get(url, headers=HEADERS, timeout=20, allow_redirects=True)
        r.raise_for_status()
        ct = r.headers.get("Content-Type", "")
        if "text/html" not in ct:
            return None
        r.encoding = r.apparent_encoding or "utf-8"
        return r.text
    except Exception as e:
        log.warning(f"  SKIP {url}: {type(e).__name__}")
        return None


def strip_soup(soup):
    for tag in soup.find_all(STRIP_TAGS):
        tag.decompose()
    for tag in soup.find_all(True):
        for attr in ["style", "class", "id", "onclick", "onmouseover"]:
            tag.attrs.pop(attr, None)
    return soup


def page_title(soup):
    og = soup.find("meta", property="og:title")
    if og and og.get("content"):
        return clean(og["content"])
    t = soup.find("title")
    return clean(t.get_text()) if t else ""


def get_links(soup, page_url):
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or is_skippable(href):
            continue
        full = norm(href)
        text = clean(a.get_text())
        if full and text:
            links.append((text, full))
    return links


def extract_meta_description(soup):
    m = soup.find("meta", attrs={"name": "description"})
    if m and m.get("content"):
        return clean(m["content"])
    og = soup.find("meta", property="og:description")
    if og and og.get("content"):
        return clean(og["content"])
    return ""


def extract_tables(soup, page_url, page_title_str, section):
    rows = []
    for table in soup.find_all("table"):
        headers = [clean(th.get_text()) for th in table.find_all("th")]
        caption = clean(table.find("caption").get_text()
                        ) if table.find("caption") else section

        table_rows = table.find_all("tr")
        if not table_rows:
            continue

        if headers:
            qa_parts = []
            for tr in table_rows:
                cells = [clean(td.get_text()) for td in tr.find_all("td")]
                if not cells:
                    continue
                pair = ", ".join(f"{h}: {c}" for h, c in zip(
                    headers, cells) if h and c)
                if pair:
                    qa_parts.append(pair)

            if qa_parts:
                question = f"What are the details in the {caption or 'data'} table?"
                answer = " | ".join(qa_parts)
                raw = " ".join(headers) + " " + " ".join(qa_parts)
                rows.append({
                    "url": page_url, "page_title": page_title_str,
                    "section": caption or section,
                    "content_type": "table",
                    "question": question,
                    "answer": answer,
                    "raw_text": clean(raw),
                    "links_on_page": "",
                })
        else:
            all_cells = [clean(td.get_text())
                         for td in table.find_all("td") if clean(td.get_text())]
            if all_cells:
                rows.append({
                    "url": page_url, "page_title": page_title_str,
                    "section": section,
                    "content_type": "table",
                    "question": f"What information is in the {section} table?",
                    "answer": " | ".join(all_cells),
                    "raw_text": " ".join(all_cells),
                    "links_on_page": "",
                })
    return rows


def heading_level(tag_name):
    return int(tag_name[1]) if tag_name and tag_name[0] == "h" and tag_name[1:].isdigit() else 99


def extract_sections(soup, page_url, page_title_str):
    rows = []
    seen_fp = set()

    body = soup.find("body") or soup
    elements = body.find_all(["h1", "h2", "h3", "h4", "h5", "p", "li", "ul",
                             "ol", "dl", "dt", "dd", "blockquote", "span", "div", "td", "th"])

    current_section = page_title_str or "General"
    current_heading = ""
    buffer_texts = []

    def flush(section, heading):
        nonlocal buffer_texts
        text = " ".join(buffer_texts).strip()
        buffer_texts = []
        if not text or len(text) < 30:
            return
        fp = fingerprint(text[:200])
        if fp in seen_fp:
            return
        seen_fp.add(fp)

        question = build_question(section, heading, page_title_str)
        rows.append({
            "url": page_url, "page_title": page_title_str,
            "section": section,
            "content_type": "paragraph",
            "question": question,
            "answer": text,
            "raw_text": text,
            "links_on_page": "",
        })

    for el in elements:
        name = el.name

        if name in ("h1", "h2", "h3", "h4", "h5"):
            flush(current_section, current_heading)
            heading_text = clean(el.get_text())
            if heading_text:
                if heading_level(name) <= 2:
                    current_section = heading_text
                current_heading = heading_text
            continue

        if name in ("ul", "ol"):
            items = [clean(li.get_text())
                     for li in el.find_all("li", recursive=False)]
            items = [i for i in items if len(i) > 3]
            if items:
                combined = " | ".join(items)
                fp = fingerprint(combined[:200])
                if fp not in seen_fp:
                    seen_fp.add(fp)
                    question = build_question(
                        current_section, current_heading, page_title_str)
                    rows.append({
                        "url": page_url, "page_title": page_title_str,
                        "section": current_section,
                        "content_type": "list",
                        "question": question,
                        "answer": combined,
                        "raw_text": combined,
                        "links_on_page": "",
                    })
            continue

        if name in ("dl",):
            dts = [clean(dt.get_text()) for dt in el.find_all("dt")]
            dds = [clean(dd.get_text()) for dd in el.find_all("dd")]
            pairs = " | ".join(f"{k}: {v}" for k,
                               v in zip(dts, dds) if k and v)
            if pairs:
                fp = fingerprint(pairs[:200])
                if fp not in seen_fp:
                    seen_fp.add(fp)
                    rows.append({
                        "url": page_url, "page_title": page_title_str,
                        "section": current_section,
                        "content_type": "definition_list",
                        "question": build_question(current_section, current_heading, page_title_str),
                        "answer": pairs, "raw_text": pairs, "links_on_page": "",
                    })
            continue

        if name in ("p", "blockquote"):
            text = clean(el.get_text())
            if text and len(text) > 20:
                buffer_texts.append(text)
            continue

        if name == "div":
            direct_text = clean(" ".join(
                str(c) for c in el.children if isinstance(c, NavigableString)
            ))
            if direct_text and len(direct_text) > 40 and not el.find(["p", "ul", "ol", "table", "h1", "h2", "h3", "h4", "h5"]):
                buffer_texts.append(direct_text)
            continue

    flush(current_section, current_heading)
    return rows


def build_question(section, heading, page_title_str):
    target = heading or section or page_title_str or "Nepal Telecom"
    target = target.strip(" |-:")

    patterns = {
        r"(chairman|chairperson)":       f"Who is the Chairman of Nepal Telecom?",
        r"managing director|md\b":       f"Who is the Managing Director of Nepal Telecom?",
        r"board of director":            f"Who are the Board of Directors of Nepal Telecom?",
        r"management team|management":   f"Who are in the management team of Nepal Telecom?",
        r"introduction|about|overview":  f"What is Nepal Telecom?",
        r"history":                      f"What is the history of Nepal Telecom?",
        r"vision":                       f"What is the vision of Nepal Telecom?",
        r"mission":                      f"What is the mission of Nepal Telecom?",
        r"fiber|ftth|fibre":             f"What fiber internet services does Nepal Telecom offer?",
        r"broadband":                    f"What broadband services does Nepal Telecom offer?",
        r"gsm":                          f"What GSM services does Nepal Telecom offer?",
        r"cdma":                         f"What CDMA services does Nepal Telecom offer?",
        r"prepaid":                      f"What prepaid plans does Nepal Telecom offer?",
        r"postpaid":                     f"What postpaid plans does Nepal Telecom offer?",
        r"tariff|rate|price|charge":     f"What are the tariff/rates for Nepal Telecom services?",
        r"package|plan|offer":           f"What packages does Nepal Telecom offer?",
        r"notice|announcement":          f"What are the latest notices from Nepal Telecom?",
        r"contact|address|phone":        f"How can I contact Nepal Telecom?",
        r"roaming":                      f"What are Nepal Telecom's international roaming services?",
        r"recharge|topup|top.up":        f"How do I recharge my Nepal Telecom number?",
        r"coverage|network":             f"What is Nepal Telecom's network coverage?",
        r"faq|frequently asked":         f"What are the frequently asked questions about Nepal Telecom?",
        r"tender|procurement":           f"What are Nepal Telecom's current tenders?",
        r"career|vacanc|job":            f"What job opportunities are available at Nepal Telecom?",
        r"download|form|document":       f"What documents/forms are available from Nepal Telecom?",
        r"sms|message":                  f"What SMS services does Nepal Telecom offer?",
        r"internet|data":                f"What internet/data services does Nepal Telecom offer?",
        r"complaint|grievance":          f"How do I file a complaint with Nepal Telecom?",
        r"service":                      f"What services does Nepal Telecom provide?",
    }

    combined = (section + " " + heading).lower()
    for pattern, question in patterns.items():
        if re.search(pattern, combined, re.I):
            return question

    return f"What is the information about '{target}' from Nepal Telecom?"


def scrape_page(html, url, session):
    soup = BeautifulSoup(html, "html.parser")
    soup = strip_soup(soup)

    ptitle = page_title(soup)
    meta_d = extract_meta_description(soup)
    links = get_links(BeautifulSoup(html, "html.parser"), url)
    int_links = [l for l in links if is_internal(
        l[1]) and not is_skippable(l[1])]
    link_str = " | ".join(f"{t}: {u}" for t, u in links[:40])

    rows = []

    if meta_d and len(meta_d) > 30:
        rows.append({
            "url": url, "page_title": ptitle,
            "section": "Page Description",
            "content_type": "meta_description",
            "question": f"What is '{ptitle}' about on Nepal Telecom's website?",
            "answer": meta_d, "raw_text": meta_d, "links_on_page": link_str,
        })

    section_rows = extract_sections(soup, url, ptitle)
    table_rows = extract_tables(soup, url, ptitle, ptitle)

    for r in section_rows + table_rows:
        r["links_on_page"] = link_str

    rows += section_rows + table_rows

    return rows, [u for _, u in int_links]


def run():
    session = requests.Session()
    visited = set()
    seen_q = set()
    queue = deque()
    seen_fp = set()
    all_rows = []

    for path in SEEDS:
        u = norm(path)
        if u not in seen_q:
            queue.append(u)
            seen_q.add(u)

    log.info(f"Starting crawl. Seeds: {len(queue)}, Max pages: {MAX_PAGES}")

    while queue and len(visited) < MAX_PAGES:
        url = queue.popleft()
        if url in visited:
            continue
        visited.add(url)
        n = len(visited)

        log.info(f"[{n:>3}/{MAX_PAGES}] {url}")
        html = fetch(url, session)
        if not html:
            continue

        rows, new_links = scrape_page(html, url, session)

        unique_rows = []
        for r in rows:
            fp = fingerprint((r["question"] + r["answer"])[:300])
            if fp not in seen_fp:
                seen_fp.add(fp)
                unique_rows.append(r)

        all_rows.extend(unique_rows)
        log.info(f"         +{len(unique_rows)} rows | queue: {len(queue)}")

        for link in new_links:
            if link not in seen_q and link not in visited:
                queue.append(link)
                seen_q.add(link)

        time.sleep(DELAY)

    log.info(
        f"\nCrawl complete. Pages: {len(visited)} | Total rows: {len(all_rows)}")

    with open(CSV_PATH, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(all_rows)

    size_kb = os.path.getsize(CSV_PATH) // 1024
    log.info(f"CSV saved: {CSV_PATH}  ({len(all_rows)} rows, {size_kb} KB)")
    print(f"\nDone! {len(all_rows)} chatbot-ready rows → {CSV_PATH}")


if __name__ == "__main__":
    run()
