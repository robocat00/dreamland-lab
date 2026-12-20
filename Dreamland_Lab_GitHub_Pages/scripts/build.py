"""Generate a static gallery from apps/; no third-party dependencies."""
import datetime as dt
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
APPS = ROOT / "apps"
GALLERY = ROOT / "gallery"
OUT = ROOT / "_site"
THUMBS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif")
CATEGORIES = ("게임", "유틸리티", "기술 데모", "기타")
ICONS = {"게임": "🎮", "유틸리티": "🛠", "기술 데모": "⚙", "기타": "◇"}

def esc(value):
    return html.escape(str(value), quote=True)

def url(path):
    return quote(path.as_posix(), safe="/")

class MetadataParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title = []
        self.meta = {}
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title": self.in_title = True
        if tag == "meta":
            k = attrs.get("name") or attrs.get("property")
            v = attrs.get("content")
            if k and v is not None: self.meta[k.lower()] = v
    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title.append(data)

def read_json(path):
    if not path.exists(): return {}
    obj = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(obj, dict):
        raise ValueError(f"{path}: JSON object required")
    return obj

def clean(s, fallback=""):
    return " ".join(str(s or fallback).split())

def thumb_for(entry, folder, meta):
    if meta.get("thumbnail"):
        p = (entry.parent / str(meta["thumbnail"])).resolve()
        if p.is_relative_to(APPS.resolve()) and p.is_file() and p.suffix.lower() in THUMBS:
            return p
        print(f"WARNING: thumbnail not found for {entry.name}: {meta['thumbnail']}", file=sys.stderr)
    base = "thumbnail" if folder else entry.stem
    for ext in THUMBS:
        for s in (ext, ext.upper()):
            p = entry.parent / (base + s)
            if p.is_file(): return p
    return None

def timestamp(path):
    # Full Git history is used in Actions, local editing falls back to file mtime.
    try:
        cp = subprocess.run(["git", "log", "-1", "--format=%ct", "--", str(path.relative_to(ROOT))],
                            cwd=ROOT, capture_output=True, text=True, check=True)
        return int(cp.stdout.strip())
    except (ValueError, OSError, subprocess.CalledProcessError):
        return int(path.stat().st_mtime)

def slug(value):
    n = re.sub(r"[^a-z0-9]+", "-", value.stem.lower()).strip("-") or "app"
    return n[:50] + "-" + hashlib.sha256(value.as_posix().encode()).hexdigest()[:10]

def entries():
    for path in sorted(APPS.iterdir(), key=lambda p:p.name.casefold()):
        if path.name.startswith("."): continue
        if path.is_file() and path.suffix.lower() in (".html", ".htm"):
            yield path, False, path.with_suffix(".json")
        elif path.is_dir() and (path / "index.html").is_file():
            yield path/"index.html", True, path/"app.json"

def scan():
    items = []
    for entry, folder, config_path in entries():
        ep = entry.relative_to(APPS)
        parser = MetadataParser()
        parser.feed(entry.read_text(encoding="utf-8-sig", errors="replace"))
        meta = {k: parser.meta.get("gallery:"+k) for k in ("title","description","category","status","thumbnail")}
        meta["title"] = meta["title"] or "".join(parser.title)
        meta["description"] = meta["description"] or parser.meta.get("description")
        meta.update(read_json(config_path))
        title = clean(meta.get("title"), entry.parent.name if folder else entry.stem)
        category = clean(meta.get("category"), "기타")
        category = {"game":"게임","utility":"유틸리티","demo":"기술 데모","other":"기타"}.get(category.lower(), category)
        if category not in CATEGORIES: category = "기타"
        thumbnail = thumb_for(entry, folder, meta)
        key = slug(ep.parent if folder else ep)
        loc = entry.parent if folder else entry
        updated = max(timestamp(loc), timestamp(config_path) if config_path.is_file() else 0,
                      timestamp(thumbnail) if thumbnail else 0)
        item = {"title":title, "category":category, "status":clean(meta.get("status")),
                "description":clean(meta.get("description")), "updated":updated,
                "entry":"apps/"+url(ep), "slug":key,
                "thumbnail":"apps/"+url(thumbnail.relative_to(APPS)) if thumbnail else None,
                "download":"downloads/"+key+".zip" if folder else "apps/"+url(ep),
                "download_name":(entry.parent.name+".zip") if folder else entry.name,
                "source":entry, "folder":folder}
        items.append(item)
    return sorted(items, key=lambda a:(-a["updated"],a["title"].casefold(),a["slug"]))

def action_link(label, href, css="linkbtn", extra=""):
    return f'<a class="{css}" href="{esc(href)}"{extra}>{esc(label)}</a>'

def card(item):
    cat, status = item["category"], item["status"]
    icon = ICONS[cat]
    cover = (f'<img src="{esc(item["thumbnail"])}" alt="{esc(item["title"])}" loading="lazy">' if item["thumbnail"]
             else f'<div class="fallback"><span class="big-icon" aria-hidden="true">{icon}</span><span class="kind">{esc(cat)}</span></div>')
    stat = f'<span class="status" data-status="{esc(status)}">{esc(status)}</span>' if status else ""
    play = "play/"+item["slug"]+"/"
    desc = f'<p class="desc">{esc(item["description"])}</p>' if item["description"] else '<div class="desc"></div>'
    return (f'<article class="card" data-category="{esc(cat)}"><a href="{esc(play)}" class="cover" data-category="{esc(cat)}" aria-label="{esc(item["title"])} 열기">{cover}</a>'
            f'<div class="body"><div class="meta"><span>{esc(cat)}</span>{stat}</div><h2><a href="{esc(play)}">{esc(item["title"])}</a></h2>{desc}'
            f'<div class="card-actions">{action_link("실행", play,"linkbtn primary")}{action_link("저장",item["download"],extra=f" download=\"{esc(item['download_name'])}\"")}</div></div></article>')

def head(title, css):
    return f'<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#111620"><title>{esc(title)}</title><link rel="stylesheet" href="{css}"></head>'

def index(items, config):
    title = config.get("title", "HTML5 Gallery")
    subtitle = config.get("subtitle", "")
    chips = "".join(f'<button class="chip" data-category="{esc(cat)}" aria-pressed="{str(cat=="전체").lower()}">{esc(cat)}</button>'
                    for cat in ("전체",*CATEGORIES))
    return (head(title,"assets/style.css") + '<body><main class="shell"><header class="mast"><div>'
            f'<h1>{esc(title)}</h1><p class="subtitle">{esc(subtitle)}</p></div><span class="count" id="visible-count">{len(items)}개 작품</span></header>'
            f'<section class="controls"><div class="filters" aria-label="카테고리">{chips}</div><label class="search"><span aria-hidden="true">⌕</span><input id="search" type="search" aria-label="작품 검색" placeholder="작품 검색"></label></section>'
            '<p class="heading">최근 업데이트순</p><section class="grid" aria-label="작품 갤러리">'
            + "".join(card(i) for i in items) + '</section><p class="empty" id="empty"'+(' hidden' if items else '')+'>표시할 작품이 없습니다.</p>'
            '<footer class="foot">HTML5 갤러리</footer></main><script src="assets/gallery.js"></script></body></html>')

def player(item, config):
    relative = "../../"
    launch = relative+item["entry"]
    down = relative+item["download"]
    metadata = " · ".join(t for t in (item["category"], item["status"]) if t)
    return (head(item["title"]+" | "+str(config.get("title", "HTML5 Gallery")),"../../assets/style.css")+
            '<body class="play-page"><header class="playbar"><a class="back" href="../../">‹ 갤러리</a>'
            f'<div class="playtitle"><h1>{esc(item["title"])}</h1><p>{esc(metadata)}</p></div><div class="play-actions">'
            f'<button class="act" id="fullscreen" type="button">전체화면</button><a class="act primary" href="{esc(launch)}" id="open-app" target="_blank" rel="noopener">직접 실행</a>'
            f'<a class="act" href="{esc(down)}" download="{esc(item["download_name"])}">다운로드</a></div></header>'
            f'<main id="stage" class="stage"><iframe id="frame" title="{esc(item["title"])}" src="{esc(launch)}" allow="fullscreen; autoplay; gamepad; accelerometer; gyroscope; magnetometer" allowfullscreen></iframe></main>'
            '<p class="play-help">키보드 입력은 게임 화면을 클릭한 후 사용하세요. 센서·카메라 등 권한 문제가 있으면 직접 실행으로 열어보세요.</p><script src="../../assets/play.js"></script></body></html>')

def build():
    if not APPS.is_dir(): raise FileNotFoundError("apps/ folder is required")
    # Reject symlinks so the public build cannot accidentally expose files outside apps/.
    for p in APPS.rglob("*"):
        if p.is_symlink(): raise ValueError(f"Symlink not supported: {p.relative_to(ROOT)}")
    config = read_json(GALLERY/"config.json")
    items = scan()
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT/"assets").mkdir(parents=True)
    (OUT/"downloads").mkdir()
    shutil.copytree(APPS,OUT/"apps",ignore=shutil.ignore_patterns(".*","__pycache__","Thumbs.db"))
    for name in ("style.css","gallery.js","play.js"): shutil.copyfile(GALLERY/name,OUT/"assets"/name)
    for item in items:
        p = OUT/"play"/item["slug"]
        p.mkdir(parents=True)
        (p/"index.html").write_text(player(item,config),encoding="utf-8")
        if item["folder"]:
            source=OUT/"apps"/item["source"].parent.relative_to(APPS)
            with zipfile.ZipFile(OUT/item["download"],"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
                for f in sorted(source.rglob("*")):
                    if f.is_file(): z.write(f, f.relative_to(source).as_posix())
    (OUT/"index.html").write_text(index(items, config),encoding="utf-8")
    (OUT/".nojekyll").touch()
    print(f"Built {len(items)} apps into {OUT.name}/")
    for i in items: print(f" - {i['title']} → {i['slug']}")

if __name__ == "__main__":
    build()
