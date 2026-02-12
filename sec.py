

import json
from bs4 import BeautifulSoup
import requests
import csv
from urllib.parse import urljoin

BASE_URL = "https://www.ntc.net.np/"
html = requests.get(BASE_URL, timeout=10).text
soup = BeautifulSoup(html, "lxml")

with open("ntc_content.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Category", "Subcategory", "Text", "URL"])

    # Headings
    for h in soup.find_all(["h1", "h2", "h3"]):
        text = h.get_text(strip=True)
        if text:
            writer.writerow(["General", "Heading", text, ""])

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

        writer.writerow([cat, sub, text, full_url])

    for section in soup.find_all(["section", "div"]):
        if "recommended" in section.get_text(strip=True).lower():
            for a in section.find_all("a", href=True):
                name = a.get_text(strip=True)
                href = a["href"]
                if name and href and href not in ["/", "#"]:
                    writer.writerow([
                        "Service",
                        "Recommended Package",
                        name,
                        urljoin(BASE_URL, href)
                    ])
            break

print("ntc_content.csv created successfully")

json.dump(model, open("model.json", "w"), indent=2)
