

from bs4 import BeautifulSoup
import requests
import csv
from urllib.parse import urljoin


source = requests.get('https://www.ntc.net.np/').text
base_url = "https://www.ntc.net.np/"


soup = BeautifulSoup(source, 'lxml')


with open("ntc_content.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Category", "Text", "URL"])

    # Headings
    for h in soup.find_all(["h1", "h2", "h3"]):
        text = h.get_text(strip=True)
        if text:
            writer.writerow(["Heading", text, ""])

    # Notices / links
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        if text:
            full_url = urljoin(base_url, a["href"])
            writer.writerow(["Link/Notice", text, full_url])
