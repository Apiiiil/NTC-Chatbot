

import requests
from bs4 import BeautifulSoup
import csv

url = "https://www.ntc.net.np/"
res = requests.get(url)
soup = BeautifulSoup(res.text, "lxml")

with open("ntc_links.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    # header row
    writer.writerow(["Text", "URL"])

    # data rows
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        href = a["href"]

        writer.writerow([text, href])
