

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import json

BASE_URL = "https://www.ntc.net.np/"

response = requests.get(BASE_URL, timeout=10)
html = response.text

soup = BeautifulSoup(html, "lxml")

dom_model = {
    "Service": {
        "Internet Service": [],
        "Mobile Service": []
    },
    "Notice": {
        "Public Notice": []
    },
    "Tariff": {
        "Pricing": []
    },
    "Maintenance": {
        "Service Update": []
    },
    "Career": {
        "Job Information": []
    },
    "Support": {
        "Customer Support": []
    },
    "Other": {
        "General Link": []
    }
}

for a in soup.find_all("a", href=True):
    text = a.get_text(strip=True)
    href = a["href"].strip()

    if not text:
        continue
    if href in ["#", "/", ""]:
        continue
    if href.startswith("javascript"):
        continue

    full_url = urljoin(BASE_URL, href)
    t = text.lower()

    if any(k in t for k in ["fiber", "internet", "broadband"]):
        cat, sub = "Service", "Internet Service"
    elif any(k in t for k in ["gsm", "4g", "mobile", "sim", "data pack"]):
        cat, sub = "Service", "Mobile Service"
    elif any(k in t for k in ["notice", "announcement", "update"]):
        cat, sub = "Notice", "Public Notice"
    elif any(k in t for k in ["tariff", "rate", "pricing"]):
        cat, sub = "Tariff", "Pricing"
    elif any(k in t for k in ["maintenance", "outage"]):
        cat, sub = "Maintenance", "Service Update"
    elif any(k in t for k in ["career", "vacancy", "job"]):
        cat, sub = "Career", "Job Information"
    elif any(k in t for k in ["contact", "support", "help"]):
        cat, sub = "Support", "Customer Support"
    else:
        cat, sub = "Other", "General Link"

    dom_model[cat][sub].append({
        "text": text,
        "url": full_url
    })


headings = []
for h in soup.find_all(["h1", "h2", "h3"]):
    heading_text = h.get_text(strip=True)
    if heading_text:
        headings.append({
            "tag": h.name,
            "text": heading_text
        })

dom_model["Page Structure"] = {
    "Headings": headings
}

with open("ntc_dom_structure.json", "w", encoding="utf-8") as f:
    json.dump(dom_model, f, indent=4, ensure_ascii=False)

print("Logical DOM structure created successfully: ntc_dom_structure.json")
