#!/usr/bin/env python
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path


DIRECT_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class ContentParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.in_js_content = False
        self.depth = 0
        self.html_parts = []
        self.text_parts = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "div" and attrs_dict.get("id") == "js_content":
            self.in_js_content = True
            self.depth = 1
        elif self.in_js_content:
            self.depth += 1

        if self.in_js_content:
            if tag == "img":
                src = attrs_dict.get("data-src") or attrs_dict.get("src") or ""
                if src:
                    self.images.append({
                        "src": html.unescape(src),
                        "alt": attrs_dict.get("alt", ""),
                        "class": attrs_dict.get("class", ""),
                    })
            attr_text = "".join(
                f' {name}="{html.escape(value, quote=True)}"' for name, value in attrs if value is not None
            )
            self.html_parts.append(f"<{tag}{attr_text}>")

    def handle_endtag(self, tag):
        if self.in_js_content:
            self.html_parts.append(f"</{tag}>")
            self.depth -= 1
            if self.depth <= 0:
                self.in_js_content = False

    def handle_data(self, data):
        if self.in_js_content:
            self.html_parts.append(html.escape(data))
            text = data.strip()
            if text:
                self.text_parts.append(text)

    def handle_entityref(self, name):
        if self.in_js_content:
            value = f"&{name};"
            self.html_parts.append(value)
            self.text_parts.append(html.unescape(value))

    def handle_charref(self, name):
        if self.in_js_content:
            value = f"&#{name};"
            self.html_parts.append(value)
            self.text_parts.append(html.unescape(value))


def fetch(url: str) -> tuple[int, str]:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.7",
        },
    )
    try:
        with DIRECT_OPENER.open(request, timeout=45) as response:
            raw = response.read()
            charset = response.headers.get_content_charset() or "utf-8"
            return response.status, raw.decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return exc.code, body


def js_string(page: str, name: str) -> str:
    patterns = [
        rf'var\s+{re.escape(name)}\s*=\s*"((?:\\.|[^"\\])*)"',
        rf"{re.escape(name)}\s*=\s*'((?:\\.|[^'\\])*)'",
    ]
    for pattern in patterns:
        match = re.search(pattern, page)
        if match:
            raw = match.group(1)
            try:
                value = json.loads(f'"{raw}"')
            except json.JSONDecodeError:
                value = raw
            return html.unescape(value).strip()
    return ""


def tag_text(page: str, pattern: str) -> str:
    match = re.search(pattern, page, flags=re.S | re.I)
    if not match:
        return ""
    value = re.sub(r"<[^>]+>", "", match.group(1))
    return html.unescape(value).strip()


def parse_article(page: str, url: str) -> dict:
    parser = ContentParser()
    parser.feed(page)
    title = js_string(page, "msg_title") or tag_text(page, r'<h1[^>]+id=["\']activity-name["\'][^>]*>(.*?)</h1>')
    digest = js_string(page, "msg_desc")
    cover = js_string(page, "msg_cdn_url")
    nickname = js_string(page, "nickname") or tag_text(page, r'<strong[^>]+id=["\']profileBt["\'][^>]*>(.*?)</strong>')
    biz = re.search(r"__biz=([^&]+)", url)
    ct = re.search(r"[?&]ct=(\d+)", url) or re.search(r"var\s+ct\s*=\s*['\"]?(\d+)", page)
    publish_time = ""
    if ct:
        try:
            publish_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(int(ct.group(1))))
        except ValueError:
            publish_time = ""

    images = []
    seen = set()
    for item in parser.images:
        src = item["src"]
        if src in seen:
            continue
        seen.add(src)
        images.append(item)

    return {
        "url": url,
        "title": title,
        "digest": digest,
        "nickname": nickname,
        "biz": urllib.parse.unquote(biz.group(1)) if biz else "",
        "publish_time": publish_time,
        "cover": cover,
        "html": "".join(parser.html_parts).strip(),
        "text": "\n".join(parser.text_parts).strip(),
        "images": images,
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    argp = argparse.ArgumentParser(description="提取公众号文章正文、图片和元数据。")
    argp.add_argument("url", help="公众号文章链接。")
    argp.add_argument("--out", required=True, help="输出目录，通常是文章工作区的 source/。")
    args = argp.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    status, page = fetch(args.url)
    (out / "raw.html").write_text(page, encoding="utf-8")
    if status >= 400:
        error = {"ok": False, "status": status, "url": args.url, "snippet": page[:1000]}
        (out / "extract_error.json").write_text(json.dumps(error, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(error, ensure_ascii=False), file=sys.stderr)
        return 1

    article = parse_article(page, args.url)
    if not article["html"] and not article["text"]:
        error = {
            "ok": False,
            "status": status,
            "url": args.url,
            "error": "未解析到 #js_content 正文，请检查页面是否需要浏览器态或 Cookie。",
            "snippet": page[:1000],
        }
        (out / "extract_error.json").write_text(json.dumps(error, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(error, ensure_ascii=False), file=sys.stderr)
        return 2

    (out / "article.html").write_text(article["html"], encoding="utf-8")
    (out / "article.txt").write_text(article["text"], encoding="utf-8")
    (out / "images.json").write_text(json.dumps(article["images"], ensure_ascii=False, indent=2), encoding="utf-8")
    metadata = {k: v for k, v in article.items() if k not in {"html", "text", "images"}}
    metadata["image_count"] = len(article["images"])
    metadata["char_count"] = len(article["text"])
    (out / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"ok": True, **metadata}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
