

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import csv

# 厚生労働省の建設安全対策ページ
URL = "https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000207439.html"

# 検索キーワード
keywords = [
    "安全",
    "足場",
    "墜落",
    "建設",
    "労働災害",
    "ガイドライン",
    "トンネル"
]

# Webページ取得
response = requests.get(URL, timeout=30)
response.raise_for_status()
response.encoding = response.apparent_encoding

# HTML解析
soup = BeautifulSoup(response.text, "html.parser")

results = []
seen = set()

# リンク一覧を取得
for a in soup.find_all("a", href=True):

    title = a.get_text(" ", strip=True)
    link = urljoin(URL, a["href"])

    # キーワード判定
    if any(word in title for word in keywords):

        if link in seen:
            continue

        seen.add(link)

        print("資料名:", title)
        print("URL:", link)
        print("-------------------")

        results.append({
            "資料名": title,
            "URL": link
        })

# CSV保存
filename = r"C:\Work\japan_construction_safety.csv"

with open(filename, "w", newline="", encoding="utf-8-sig") as f:

    writer = csv.DictWriter(
        f,
        fieldnames=["資料名", "URL"]
    )

    writer.writeheader()
    writer.writerows(results)

print("取得件数:", len(results))
print("保存先:", filename)

