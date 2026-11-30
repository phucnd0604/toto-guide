#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cổng cứng: ảnh phải đúng trang, đúng folder, đúng thứ tự, đúng mục H2 và nằm cạnh bước của nó.

Sáu điều kiện, vi phạm một điều là FAIL:
  1. Mỗi ảnh dùng trong pages/<loại>/<slug>.html phải nằm trong images/<loại>/<slug>/ của chính trang đó.
  2. Mọi file trong folder ảnh của trang đều được dùng; không thiếu file, không dùng trùng.
  3. Dãy ảnh trong trang là dãy con đúng thứ tự xuất hiện ở nguồn.
  4. Ảnh nằm dưới đúng mục H2 như nguồn. Đối chiếu theo THỨ TỰ mục chứ không theo chữ,
     vì heading đã dịch sang tiếng Việt.
  5. Ảnh không bọc trong <details> (gallery gập): ảnh là nội dung đọc, phải nằm ngay sau bước
     nó minh họa, không phải thứ phải bấm mở rồi tự map sang đoạn văn.
  6. Mục mà NGUỒN xen ảnh giữa các bước (≥2 đoạn văn có ảnh) thì trang cũng phải xen: không được
     dồn toàn bộ ảnh xuống sau đoạn văn cuối.

Nguồn đối chiếu lấy từ cache cục bộ (gitignore):
  .tmp-src/<loại>/<slug>.json   {"sections": [{"heading": "...", "images": ["a.webp"]}]}
  .tmp-src/<loại>/<slug>.html   trang nguồn thô, tự tách mục theo <h2>
  --refresh                     tải lại trang nguồn (URL trong metadata) rồi ghi cache .html

Dùng: python tool/check-image-match.py [--refresh] [--refresh-missing] [--type LOẠI] [slug ...]
  --refresh          tải lại toàn bộ trang nguồn
  --refresh-missing  chỉ tải trang nguồn chưa có trong cache (dùng cho CI có cache)
Thoát mã 1 nếu có FAIL.
"""
from __future__ import annotations

import importlib.util
import json
import os
import posixpath
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES_DIR = os.path.join(ROOT, "pages")
CACHE_DIR = os.path.join(ROOT, ".tmp-src")
UA = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    )
}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import source_sections as shared  # noqa: E402  (định nghĩa "mục" dùng chung cho mọi cổng)

read_text = shared.read_text
norm_name = shared.norm_name


def load_build_module():
    path = os.path.join(ROOT, "tool", "build-pages.py")
    spec = importlib.util.spec_from_file_location("build_pages", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_sections(kind, slug):
    """Mục của nguồn, đọc qua module dùng chung (cache .json hoặc .html)."""
    path = shared.cache_path(ROOT, kind, slug)
    if path is None:
        return None
    if path.endswith(".json"):
        try:
            json.loads(read_text(path))
        except ValueError:
            return {"error": "cache JSON lỗi: %s" % (kind + "/" + slug + ".json")}
    return {"sections": shared.source_sections(ROOT, kind, slug), "path": path}


def proxy_url(url):
    parts = urllib.parse.urlsplit(url)
    host = parts.hostname.replace(".", "-") + ".translate.goog"
    query = parts.query + "&" if parts.query else ""
    query += "_x_tr_sl=en&_x_tr_tl=vi&_x_tr_hl=en"
    return urllib.parse.urlunsplit(("https", host, parts.path, query, ""))


def wp_rest_url(url):
    """Địa chỉ WP REST API cùng host, dùng khi trang chương không tải được nguyên vẹn."""
    parts = urllib.parse.urlsplit(url)
    segments = [seg for seg in parts.path.split("/") if seg]
    if not segments:
        return ""
    query = "slug=%s&_fields=content" % urllib.parse.quote(segments[-1])
    return urllib.parse.urlunsplit(
        (parts.scheme or "https", parts.netloc, "/wp-json/wp/v2/pages", query, "")
    )


def rest_html(payload):
    """content.rendered của REST API, bọc <article> để source_sections tách mục như trang thật."""
    try:
        items = json.loads(payload)
    except ValueError:
        return ""
    if not isinstance(items, list) or not items:
        return ""
    html = (items[0].get("content") or {}).get("rendered") or ""
    return "<article>" + html + "</article>" if html else ""


def looks_like_chapter(text):
    """Trang chương thật phải có <h2> và ảnh nguồn; trang chặn vài chục KB thì không có gì."""
    return bool(re.search(r"<h2\b", text or "", re.I)) and "/uploads/" in (text or "")


def refresh_cache(kind, slug, url):
    """Tải trang nguồn: thử trang chương, rồi WP REST API, rồi proxy Google Translate.

    Vì sao có ba đường: GitHub Actions bị chặn ở đường tải trang chương và chỉ nhận về
    ~12 KB trang chặn, nên cổng ảnh báo 269 lỗi "không có trong nguồn" thay vì nói đúng
    là không tải được nguồn. Mọi đường đều phải qua looks_like_chapter() trước khi ghi cache.
    """
    errors = []
    attempts = [("trang chương", url)]
    rest = wp_rest_url(url)
    if rest:
        attempts.append(("WP REST API", rest))
    attempts.append(("proxy Google Translate", proxy_url(url)))
    for label, target in attempts:
        try:
            request = urllib.request.Request(target, headers=UA)
            raw = urllib.request.urlopen(request, timeout=90).read().decode("utf-8", "replace")
        except (urllib.error.URLError, ValueError, OSError) as exc:
            errors.append("%s (%s): %s" % (label, target, exc))
            continue
        data = rest_html(raw) if label == "WP REST API" else raw
        if not looks_like_chapter(data):
            errors.append(
                "%s (%s): trả về %d ký tự, không giống trang chương" % (label, target, len(raw))
            )
            continue
        folder = os.path.join(CACHE_DIR, kind)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, slug + ".html")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(data)
        print("  đã cache nguồn %s/%s (%d ký tự, qua %s)" % (kind, slug, len(data), label))
        return True
    print("  KHÔNG tải được nguồn %s/%s:" % (kind, slug))
    for message in errors:
        print("    " + message)
    return False


def page_sections(entry):
    kind, slug = entry["type"], entry["slug"]
    path = os.path.join(PAGES_DIR, kind, slug + ".html")
    if not os.path.isfile(path):
        return None
    return shared.page_split(read_text(path))


H2_SECTION = re.compile(r"(?=<h2\b)", re.I)
P_START = re.compile(r"<p\b", re.I)


def h2_sections(text):
    """[(heading, văn bản mục)] theo thứ tự, đã bỏ mục site-chrome như shared.split_sections()."""
    out = []
    for chunk in H2_SECTION.split(text):
        match = re.match(r"<h2\b[^>]*>(.*?)</h2>", chunk, re.I | re.S)
        if not match:
            continue
        heading = shared.norm_text(match.group(1))
        if shared.is_chrome_heading(heading):
            continue
        out.append((heading, chunk))
    return out


def source_groups_with_image(section):
    """Số đoạn văn của NGUỒN mà ngay sau nó có ảnh (trước đoạn kế tiếp)."""
    count = 0
    for part in re.split(r"(?=<p\b)", section, flags=re.I)[1:]:
        if "/uploads/" in part:
            count += 1
    return count


def images_all_after_text(section):
    """True khi mọi <figure> đứng sau mọi <p> — tức ảnh bị dồn xuống cuối mục."""
    paragraphs = [m.start() for m in P_START.finditer(section)]
    figures = [m.start() for m in re.finditer(r"<figure\b", section, re.I)]
    if len(paragraphs) < 2 or len(figures) < 2:
        return False
    return min(figures) > max(paragraphs)


SOURCE_OVERRIDE = None  # --from FILE: coi file cục bộ là nguồn của slug đang kiểm


def check(entry, refresh, refresh_missing=False):
    kind, slug = entry["type"], entry["slug"]
    source_url = entry["meta"].get("source", "")
    cache_file = shared.cache_path(ROOT, kind, slug)
    cached = bool(cache_file) and os.path.exists(cache_file)
    # Cache hỏng (trang chặn vài chục KB) phải tải lại, kể cả khi tên file đã có: để nguyên thì
    # cổng báo "không có trong nguồn" cho toàn bộ ảnh, che mất nguyên nhân thật là nguồn bị chặn.
    corrupt = (
        cached
        and cache_file.endswith(".html")
        and not looks_like_chapter(read_text(cache_file))
    )
    if corrupt:
        print("  cache nguồn %s/%s hỏng/không giống trang chương -> tải lại" % (kind, slug))
    if source_url and not SOURCE_OVERRIDE and (refresh or (refresh_missing and not cached) or corrupt):
        refresh_cache(kind, slug, source_url)
    sections = page_sections(entry)
    if sections is None:
        return ["%s/%s: chưa sinh trang" % (kind, slug)]
    fails = []
    body_path = os.path.join(ROOT, "content", kind, slug + ".body.html")
    body_text = read_text(body_path) if os.path.isfile(body_path) else ""
    if re.search(r"<details\b", body_text, re.I):
        fails.append(
            "%s/%s: ảnh còn bọc trong <details> — ảnh phải nằm ngay sau bước nó minh họa, "
            "không phải gallery gập" % (kind, slug)
        )
    folder = os.path.join(ROOT, "images", kind, slug)
    files = sorted(f.lower() for f in os.listdir(folder)) if os.path.isdir(folder) else []
    prefix = "images/%s/%s/" % (kind, slug)

    used, seen = [], set()
    for index, (heading, images) in enumerate(sections):
        for raw in images:
            name = norm_name(raw)
            used.append((index, heading, raw, name))
            resolved = posixpath.normpath(
                posixpath.join("pages", kind, urllib.parse.unquote(raw.split("?")[0]))
            )
            if not resolved.startswith(prefix):
                fails.append("%s: ảnh lẫn trang/không đúng folder: %s" % (heading[:32], raw))
            if name in seen:
                fails.append("%s: ảnh dùng trùng: %s" % (heading[:32], name))
            seen.add(name)

    for _, heading, _, name in used:
        if name not in files:
            fails.append("%s: thiếu file images/%s/%s/%s" % (heading[:32], kind, slug, name))
    for name in files:
        if name not in seen:
            fails.append("%s: file không được dùng: %s" % (kind + "/" + slug, name))

    if used:
        if SOURCE_OVERRIDE:
            source = {"sections": shared.source_split(read_text(SOURCE_OVERRIDE)),
                      "path": SOURCE_OVERRIDE}
        else:
            source = load_sections(kind, slug)
        if source is None:
            fails.append(
                "%s: chưa có cache nguồn (.tmp-src/%s/%s.html) — chạy --refresh" % (kind + "/" + slug, kind, slug)
            )
        elif "error" in source:
            fails.append(source["error"])
        else:
            source_sections = source["sections"]
            if len(source_sections) != len(sections):
                fails.append(
                    "%s: số mục H2 lệch nguồn (%d mục trong trang, %d mục nguồn)"
                    % (kind + "/" + slug, len(sections), len(source_sections))
                )
            # Điều kiện 6: nguồn xen ảnh giữa các bước thì trang cũng phải xen.
            if str(source.get("path", "")).endswith(".html"):
                source_texts = h2_sections(shared.article_html(read_text(source["path"])))
                body_texts = h2_sections(body_text)
                if len(source_texts) == len(body_texts) == len(source_sections):
                    for (source_heading, source_text), (heading, section_text) in zip(
                        source_texts, body_texts
                    ):
                        groups = source_groups_with_image(source_text)
                        if groups >= 2 and images_all_after_text(section_text):
                            fails.append(
                                "%s: ảnh dồn xuống cuối mục — nguồn xen ảnh giữa %d bước, "
                                "phải đặt ảnh ngay sau bước nó minh họa" % (heading[:40], groups)
                            )
            positions = {}
            counter = 0
            for section_index, (heading, images) in enumerate(source_sections):
                for name in images:
                    if name not in positions:
                        positions[name] = (section_index, counter)
                    counter += 1
            last = -1
            for section_index, heading, _, name in used:
                if name not in positions:
                    fails.append(
                        "%s: ảnh %s không có trong nguồn (lẫn trang?)" % (heading[:32], name)
                    )
                    continue
                source_index, order = positions[name]
                if source_index != section_index:
                    source_heading = source_sections[source_index][0]
                    fails.append(
                        '%s: ảnh %s thuộc mục nguồn "%s"'
                        % (heading[:32], name, source_heading[:48])
                    )
                if order < last:
                    fails.append("%s: ảnh %s bị đảo thứ tự so với nguồn" % (heading[:32], name))
                last = max(last, order)
    return fails


def main():
    global SOURCE_OVERRIDE
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    refresh = "--refresh" in sys.argv
    if "--from" in sys.argv:
        index = sys.argv.index("--from")
        if index + 1 >= len(sys.argv):
            print("--from cần một đường dẫn file nguồn")
            return 1
        raw_from = sys.argv[index + 1]
        SOURCE_OVERRIDE = raw_from if os.path.isabs(raw_from) else os.path.join(ROOT, raw_from)
        if raw_from in args:
            args.remove(raw_from)
        if not os.path.isfile(SOURCE_OVERRIDE):
            print("không thấy file nguồn: %s" % SOURCE_OVERRIDE)
            return 1
    refresh_missing = "--refresh-missing" in sys.argv
    type_filter = None
    if "--type" in sys.argv:
        index = sys.argv.index("--type")
        if index + 1 < len(sys.argv):
            type_filter = sys.argv[index + 1]
            if type_filter in args:
                args.remove(type_filter)

    build = load_build_module()
    ctx = build.load_site(os.path.join(ROOT, "content"))
    if ctx["errors"]:
        for message in ctx["errors"]:
            print("LỖI: " + message)
        return 1

    entries = [e for e in ctx["entries"] if not type_filter or e["type"] == type_filter]
    if args:
        wanted = set(args)
        entries = [e for e in entries if e["slug"] in wanted]
        known = {e["slug"] for e in ctx["entries"]}
        for slug in sorted(wanted - known):
            print("bỏ qua %r: không có trong content/" % slug)

    if SOURCE_OVERRIDE and len(entries) != 1:
        print("--from chỉ dùng được với đúng MỘT slug (đang có %d) — bỏ --from để kiểm bình thường"
              % len(entries))
        return 1

    failures = 0
    for entry in entries:
        fails = check(entry, refresh, refresh_missing)
        label = "%s/%s" % (entry["type"], entry["slug"])
        print("%-34s %s" % (label, "PASS" if not fails else "FAIL (%d lỗi)" % len(fails)))
        for message in fails[:12]:
            print("    - " + message)
        if len(fails) > 12:
            print("    ... còn %d lỗi" % (len(fails) - 12))
        failures += 1 if fails else 0

    known = {(e["type"], e["slug"]) for e in ctx["entries"]}
    for kind in build.PAGE_TYPES:
        folder = os.path.join(ROOT, "images", kind)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if os.path.isdir(os.path.join(folder, name)) and (kind, name) not in known:
                print("FAIL: images/%s/%s/ không có trang tương ứng trong content/" % (kind, name))
                failures += 1

    print("-" * 70)
    print("Trang kiểm=%d | FAIL=%d -> %s" % (len(entries), failures, "PASS" if not failures else "FAIL"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
