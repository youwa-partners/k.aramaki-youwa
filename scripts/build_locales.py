"""Build static Japanese, English and Korean pages from the Japanese pages and translation catalogs."""
from copy import deepcopy
import json
from pathlib import Path
import re
from urllib.parse import quote, urlsplit

from lxml import etree, html

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
NAMES = {"ja": "日本語", "en": "English", "ko": "한국어"}
PAGES = ("index", "philosophy", "education", "overseas")
LOCALES = {"ja": "ja_JP", "en": "en_US", "ko": "ko_KR"}
CJK = re.compile(r"[ぁ-ヿ㐀-鿿　-〿！-￯]")
MAIL_PREFIX = {"ja": "【悠和パートナーズ】", "en": "[YOUWA Partners] ", "ko": "[YOUWA 파트너스] "}


def translate(value, catalog):
    if not value:
        return value
    key = value.strip()
    if key in catalog:
        return value.replace(key, catalog[key], 1)
    if CJK.search(key):
        raise ValueError(f"Missing translation for {key!r}")
    return value


def localize(doc, lang, catalog):
    doc.set("lang", lang)
    for element in doc.iter():
        source_text = element.text
        if element.get("translate") != "no":
            element.text = translate(element.text, catalog)
        element.tail = translate(element.tail, catalog)
        for key in ("alt", "aria-label", "aria-roledescription", "value", "title", "content"):
            if key in element.attrib:
                element.set(key, translate(element.get(key), catalog))
        if element.get("lang") == "ja" or (element.get("lang") == "en" and element.text != source_text):
            element.set("lang", lang)
        for key in ("src", "href"):
            url = element.get(key, "")
            if url.startswith("assets/") or url in ("styles.css", "site.js"):
                element.set(key, "../" + url)
    for link in doc.xpath('//a[starts-with(@href,"tel:")]'):
        link.text = "+81 93 243 3119"
    for label in doc.xpath('//dt[.=$fax]/following-sibling::dd[1]', fax=catalog["FAX番号"]):
        label.text = "+81 93 243 3720"
    for span in doc.xpath('//h1/span[following-sibling::*[1][self::span]]'):
        if not span.tail:
            span.tail = " "
    for br in doc.iter('br'):
        br.tail = " " + (br.tail or "").lstrip()
    for para in doc.xpath('//p[@class="business-intro"]'):
        para.text = para.text.rstrip() + " "
        spans = para.findall("span")
        spans[0].tail = ", "
        spans[1].tail = ", and " if lang == "en" else ", "
        if lang == "en":
            spans[2].text = spans[2].text.removeprefix("and ")
        else:
            spans[2].tail = "를 담당합니다."
    if lang == "en":
        for price in doc.xpath('//p[@class="course-price"]'):
            amount = price.find("span")
            price.text = "From "
            amount.text = "¥" + amount.text
            amount.tail = None
    for spelling in doc.xpath('//dl[contains(concat(" ", @class, " "), " directory-people ")]/div/dd/small[@lang="en"]'):
        person = spelling.getparent()
        if lang == "ko" or (person.text or "").strip() == (spelling.text or "").strip():
            person.remove(spelling)
    for preload in doc.xpath('//link[@as="font"]'):
        filename, fmt = ("display-ko.woff2", "woff2") if lang == "ko" else ("serif-latin.woff", "woff")
        preload.set("href", "../assets/" + filename)
        preload.set("type", "font/" + fmt)


def prepare_page(doc, lang, name, origin):
    head = doc.find("head")
    path = name + ".html"
    prefix = "" if lang == "ja" else "../"
    routes = {code: ("" if code == "ja" else code + "/") + path for code in NAMES}
    nav = doc.xpath('//nav[@class="language-list"]')[0]
    for code, label in NAMES.items():
        a = etree.SubElement(nav, "a", href=prefix + routes[code], hreflang=code, lang=code)
        a.text = label
        if code == lang:
            a.set("aria-current", "page")
        etree.SubElement(head, "link", rel="alternate", hreflang=code, href=origin + routes[code])
    etree.SubElement(head, "link", rel="alternate", hreflang="x-default", href=origin + routes["ja"])
    etree.SubElement(head, "link", rel="canonical", href=origin + routes[lang])
    head.xpath('meta[@property="og:url"]')[0].set("content", origin + routes[lang])
    head.xpath('meta[@property="og:locale"]')[0].set("content", LOCALES[lang])
    mail = doc.get_element_by_id("email-action")
    address = mail.get("href").split("?")[0]
    selected = doc.xpath('//select[@id="inquiry"]/option[@selected]')[0]
    mail.set("href", address + "?subject=" + quote(MAIL_PREFIX[lang] + selected.get("value")))
    mail.set("data-prefix", MAIL_PREFIX[lang])
    output = DIST / routes[lang]
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(html.tostring(doc, encoding="utf-8", doctype="<!doctype html>"))


def main():
    catalogs = {lang: json.loads((ROOT / "locales" / f"{lang}.json").read_text()) for lang in ("en", "ko")}
    for name in PAGES:
        page = html.fromstring((DIST / (name + ".html")).read_bytes(), parser=html.HTMLParser(encoding="utf-8"))
        url = urlsplit(page.xpath('//meta[@property="og:url"]')[0].get("content"))
        origin = f"{url.scheme}://{url.netloc}/"
        for element in page.xpath('//nav[@class="language-list"]/a | //head/link[@rel="alternate" or @rel="canonical"]'):
            element.getparent().remove(element)
        for lang in NAMES:
            doc = deepcopy(page)
            if lang != "ja":
                localize(doc, lang, catalogs[lang])
            prepare_page(doc, lang, name, origin)


if __name__ == "__main__":
    main()
