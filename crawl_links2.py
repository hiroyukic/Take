
# crawl_links.py
import argparse
import csv
import sys
import time
from collections import deque
from html.parser import HTMLParser
from urllib.error import URLError
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.request import Request, urlopen


class AnchorParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self._text = None

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            href = next((value for key, value in attrs if key.lower() == "href"), None)
            self._text = [href, []] if href else None

    def handle_data(self, data):
        if self._text is not None:
            self._text[1].append(data)

    def handle_endtag(self, tag):
        if tag.lower() == "a" and self._text is not None:
            href, text_parts = self._text
            self.links.append((href, " ".join("".join(text_parts).split())))
            self._text = None


def main():
    parser = argparse.ArgumentParser(description="同じホストのページを巡回してリンクをCSVに保存します")
#    parser.add_argument("url", type=str, default="https:\/\/zenkei.or.jp\/fax", help="巡回を開始するURL")
    parser.add_argument("url",  help="巡回を開始するURL")
    parser.add_argument("-o", "--output", default="links.csv", help="出力CSV（既定: links.csv）")
    parser.add_argument("--max-pages", type=int, default=200, help="巡回する最大ページ数")
    parser.add_argument("--delay", type=float, default=1.0, help="リクエスト間の待ち時間（秒）")
    #args = parser.parse_args()

#    start = urldefrag(args.url).url
 #   start = urldefrag( "https://zenkei.or.jp/fax" ).url
    start = urldefrag( "https://zenkei.or.jp" ).url
    start_parts = urlsplit(start)
    if start_parts.scheme not in ("http", "https") or not start_parts.hostname:
        parser.error("URLには http:// または https:// から始まるURLを指定してください")
    #if args.max_pages < 1 or args.delay < 0:
   #     parser.error("--max-pages は2以上、--delay は0以上にしてください")

    allowed_host = start_parts.hostname.lower()
    queue = deque([start])
    visited = set()
    rows = []

    #while queue and len(visited) < args.max_pages:
    #    page_url = queue.popleft()
    while queue and len(visited) < 100:
#        page_url = "https://zenkei.or.jp/fax"
        page_url = queue.popleft()

#        print(f"■ {page_url}", text)
        print(f"■ {page_url}ーーーーーーーーーーー ")

        if page_url in visited:
            continue
        visited.add(page_url)

        request = Request(page_url, headers={"User-Agent": "LinkCollector/1.0"})
        try:
            with urlopen(request, timeout=15) as response:
                final_url = response.geturl()
                if (urlsplit(final_url).hostname or "").lower() != allowed_host:
                    continue
                content_type = response.headers.get_content_type()
                if content_type != "text/html":
                    continue
                charset = response.headers.get_content_charset() or "utf-8"
                html = response.read().decode(charset, errors="replace")
        except (URLError, OSError, UnicodeError) as exc:
            print(f"取得できませんでした: {page_url}: {exc}", file=sys.stderr)
            continue

        link_parser = AnchorParser()
        link_parser.feed(html)

        for href, text in link_parser.links:
            target = urldefrag(urljoin(final_url, href)).url
            parts = urlsplit(target)

            print(target, text)


            if parts.scheme not in ("http", "https") or not parts.hostname:
                continue

            rows.append((final_url, target, text))

            # キュー追加
            if parts.hostname.lower() == allowed_host and target not in visited:
                queue.append(target)

#        if queue and args.delay:
#            time.sleep(args.delay)
#        if queue and 10:
#            time.sleep(10)


# 出力
#    with open(args.output, "w", newline="", encoding="utf-8-sig") as file:
    with open("output.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["取得元URL", "リンク先URL", "リンク文字列"])
        writer.writerows(rows)

#    print(f"{len(visited)}ページを確認し、{len(rows)}件のリンクを {args.output} に保存しました。")
    print(f"{len(visited)}ページを確認し、{len(rows)}件のリンクを {"output.csv"} に保存しました。")


if __name__ == "__main__":
    main()

#    main("https://zenkei.or.jp\/fax")


