"""从 Excel 生成影视目录、搜索索引和站点地图。"""

import json
import re
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit
from xml.etree import ElementTree

from jinja2 import Environment, FileSystemLoader, select_autoescape
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = Environment(
    loader=FileSystemLoader(ROOT / "templates"),
    autoescape=select_autoescape(("html",)),
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)
CARD_FIELDS = {
    "poster": "封面图片路径",
    "title": "主标题",
    "subtitle": "副标题",
    "description": "概要",
    "language": "语言",
    "subtitle_text": "字幕",
    "directory": "目录路径",
    "download_name": "网盘名称",
    "download_link": "下载链接",
    "password": "解压密码",
    "footer": "卡片页脚",
}


def read_config():
    config = {}
    content = (ROOT / "res/README.md").read_text(encoding="utf-8")
    for block in re.findall(r"```\n(.*?)\n```", content, re.DOTALL):
        for line in block.splitlines():
            key, separator, value = line.partition("=")
            if separator and not key.lstrip().startswith("#"):
                config[key.strip()] = value.strip()
    return config


def read_workbook():
    workbook = load_workbook(ROOT / "res/data.xlsx", read_only=True)
    sheets = {}
    try:
        for sheet in workbook:
            rows = sheet.values
            headers = next(rows, ())
            sheets[sheet.title] = [
                {key: str(value).strip() if value is not None else "" for key, value in zip(headers, row) if key}
                for row in rows
                if any(value is not None and str(value).strip() for value in row)
            ]
    finally:
        workbook.close()
    return sheets


def split_labels(value):
    return [part.strip() for part in re.split(r"[,，;；]", value) if part.strip()]


def cover_path(root, path):
    if urlsplit(path).scheme or path.startswith("/"):
        return path
    return root + path.removeprefix("./")


def make_cards(rows):
    cards = [{field: row.get(column, "") for field, column in CARD_FIELDS.items()} for row in rows]
    # 首个同名条目保留旧锚点，也为标题看起来像编号后缀的条目保留其旧锚点。
    bases = ["card-" + re.sub(r"[^a-zA-Z0-9\u4e00-\u9fa5]", "-", card["title"])[:50] for card in cards]
    reserved = set(bases)
    used = set()
    for card, row, base in zip(cards, rows, bases):
        anchor = base
        suffix = 2
        while anchor in used or (anchor != base and anchor in reserved):
            anchor = f"{base}-{suffix}"
            suffix += 1
        used.add(anchor)
        card["anchor"] = anchor
        card["formats"] = split_labels(row.get("支持格式", ""))
    return cards


def make_sections(sheets):
    covers = sheets.get("index", [])
    covers_by_title = {row.get("主标题"): row for row in covers}
    titles = [title for title in sheets if title != "index"]
    sections = []
    for index, title in enumerate(titles, 1):
        fallback = covers[index - 1] if index <= len(covers) else {}
        if fallback.get("主标题") in titles:
            fallback = {}
        cover = covers_by_title.get(title, fallback)
        section_id = f"section-{index:02d}"
        sections.append({
            "id": section_id,
            "path": f"sections/{section_id}.html",
            "title": cover.get("主标题") or title,
            "description": cover.get("概要", ""),
            "poster": cover.get("封面图片路径", ""),
            "tags": split_labels(cover.get("标签列表", "")),
            "cards": make_cards(sheets[title]),
        })
    return sections


def write_text(path, content):
    (ROOT / path).write_text(content, encoding="utf-8", newline="\n")


def collection_data(domain, canonical, site_name, title, description, entries, section_name=None):
    website_id = f"{domain}#website"
    website = {
        "@type": "WebSite",
        "@id": website_id,
        "url": domain,
        "name": site_name,
        "inLanguage": "zh-CN",
    }
    collection = {
        "@type": "CollectionPage",
        "@id": canonical,
        "url": canonical,
        "name": title,
        "description": description,
        "inLanguage": "zh-CN",
        "isPartOf": {"@id": website_id},
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(entries),
            "itemListElement": [
                {"@type": "ListItem", "position": index, "name": name, "url": urljoin(canonical, url)}
                for index, (name, url) in enumerate(entries, 1)
            ],
        },
    }
    graph = [website, collection]
    if section_name:
        breadcrumb_id = f"{canonical}#breadcrumb"
        collection["breadcrumb"] = {"@id": breadcrumb_id}
        graph.append({
            "@type": "BreadcrumbList",
            "@id": breadcrumb_id,
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": site_name, "item": domain},
                {"@type": "ListItem", "position": 2, "name": section_name, "item": canonical},
            ],
        })
    return {"@context": "https://schema.org", "@graph": graph}


def card_name(card):
    return " ".join(filter(None, (card["title"], card["subtitle"])))


def section_description(section):
    title, cards = section["title"], section["cards"]
    if not cards:
        return f"{title}暂未收录影视条目。"
    names = {}
    for card in cards:
        if card["title"]:
            names.setdefault(card["title"], card_name(card))
        if len(names) == 2:
            break
    examples = "，例如" + "、".join(names.values()) if names else ""
    return f"{title}收录 {len(cards)} 条影视条目{examples}。可查看作品简介、语言、字幕、格式和下载信息。"


def write_discovery_files(domain, sections):
    root = ElementTree.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in ["", *(section["path"] for section in sections)]:
        entry = ElementTree.SubElement(root, "url")
        ElementTree.SubElement(entry, "loc").text = urljoin(domain, path)
    ElementTree.indent(root, space="  ")
    xml = ElementTree.tostring(root, encoding="unicode")
    write_text("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n' + xml + "\n")
    write_text(
        "robots.txt",
        f"User-agent: *\nAllow: /\n\nSitemap: {urljoin(domain, 'sitemap.xml')}\n",
    )


def main():
    config = read_config()
    domain = config["SEO_DOMAIN"].rstrip("/") + "/"
    sections = make_sections(read_workbook())
    indexed_sections = [section for section in sections if section["cards"]]
    search_index = []
    for section in sections:
        for card in section["cards"]:
            search_index.append({
                "title": card["title"],
                "subtitle": card["subtitle"],
                "description": card["description"],
                "section": section["title"],
                "language": card["language"],
                "subtitles": card["subtitle_text"],
                "formats": card["formats"],
                "url": f"{section['path']}#{quote(card['anchor'])}",
            })

    site_name = config["INDEX_TITLE"].strip("📺 ")
    home_title = config.get("SEO_TITLE") or config["SITE_TITLE"]
    home_description = config["SEO_DESCRIPTION"]
    site_image = config.get("SEO_IMAGE", "docs/movies.webp")
    common = {
        "config": config,
        "sections": sections,
        "total": len(search_index),
        "site_name": site_name,
        "cover_path": cover_path,
    }
    home_artwork = [cover_path("./", section["poster"]) for section in sections if section["poster"]][:3]
    home = TEMPLATES.get_template("index-tpl.html").render(
        **common,
        root="./",
        canonical=domain,
        title=home_title,
        description=home_description,
        social_image=urljoin(domain, site_image),
        image_alt=site_name,
        indexable=True,
        artwork=home_artwork,
        structured_data=collection_data(
            domain, domain, site_name, home_title, home_description,
            [(section["title"], section["path"]) for section in sections],
        ),
    )

    section_template = TEMPLATES.get_template("section-tpl.html")
    pages = []
    for index, section in enumerate(sections):
        name = section["title"]
        title = f"{name}｜{site_name}"
        description = section_description(section)
        canonical = urljoin(domain, section["path"])
        indexable = bool(section["cards"])
        cover = cover_path("../", section["poster"]) if section["poster"] else ""
        posters = list(dict.fromkeys(card["poster"] for card in section["cards"] if card["poster"] and card["poster"] != cover))
        artwork = posters[:2] if cover else posters[:3]
        if cover:
            artwork.insert(1, cover)
        entries = [
            (card_name(card), f"#{quote(card['anchor'])}")
            for card in section["cards"]
        ]
        pages.append(section_template.render(
            **common,
            root="../",
            section=section,
            canonical=canonical,
            title=title,
            description=description,
            social_image=urljoin(domain, section["poster"] or site_image),
            image_alt=f"{name}封面" if cover else site_name,
            indexable=indexable,
            artwork=artwork,
            previous=sections[index - 1] if index else None,
            following=sections[index + 1] if index + 1 < len(sections) else None,
            structured_data=collection_data(domain, canonical, site_name, title, description, entries, name)
            if indexable else None,
        ))

    (ROOT / "sections").mkdir(exist_ok=True)
    write_text("index.html", home)
    for section, html in zip(sections, pages):
        write_text(section["path"], html)
    write_text("search-index.json", json.dumps(search_index, ensure_ascii=False, separators=(",", ":")) + "\n")
    write_discovery_files(domain, indexed_sections)
    print(f"生成首页、{len(sections)} 个分类页和 {len(search_index)} 条搜索索引。")


if __name__ == "__main__":
    main()
