#!/usr/bin/env python3
"""
Törli az összes linket és URL-t az md fájlokból.
Kezeli:
 - ![alt](url)  képlinkek
 - [text](url)  markdown linkek (megtartja a text-et, üresnél törli)
 - <https://...> autolinkek
 - [id]: https://... referencia definíciók
 - https://..., http://..., ftp://... puszta URL-ek
 - www. ... puszta URL-ek
Nagy fájlokra optimalizálva (stream helyett teljes beolvasás, de 3M bőven memória barát)
"""
import re
import pathlib
import sys

# Config
KEEP_LINK_TEXT = True  # ha True, [text](url) -> text, ha False -> teljesen törli
REMOVE_CITATION_MARKERS = False  # ha True, törli a police+1, cyberthreat+2 jellegű hivatkozásokat is

# Regexek
re_image = re.compile(r'!\[[^\]]*\]\([^)]+\)')
re_md_link = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
re_autolink = re.compile(r'<https?://[^>]+>')
re_refdef = re.compile(r'^[ \t]*\[[^\]]+\]:\s*https?://\S+.*$', flags=re.MULTILINE)
re_bare_https = re.compile(r'https?://[^\s\)\]\}\"\',<>`]+')
re_bare_ftp = re.compile(r'ftp://[^\s\)\]\}\"\',<>`]+')
re_bare_www = re.compile(r'www\.[^\s\)\]\}\"\',<>`]+')
# Perplexity citation szerű: word+digit , pl police+1, cyberthreat+2, stb.police+1
re_citation = re.compile(r'\b[a-zA-Z0-9\.\-]+\+\d+\b')

# Üres zárójelek maradék
re_empty_brackets = re.compile(r'\[\]')

def clean_text(text: str):
    stats = {}
    # 1. képek
    m = re_image.findall(text)
    stats['image_markdown'] = len(m)
    text = re_image.sub('', text)

    # 2. markdown linkek
    # számoljuk
    links = list(re_md_link.finditer(text))
    stats['md_links'] = len(links)
    def repl(m):
        inner = m.group(1)
        url = m.group(2)
        # Ha a link képlink volt már töröltük, de maradhat edge case
        # Ha KEEP_LINK_TEXT és van szöveg, tartsuk meg
        if KEEP_LINK_TEXT:
            return inner  # üresnél '' lesz -> törli
        else:
            return ''
    text = re_md_link.sub(repl, text)

    # 3. autolink
    stats['autolink'] = len(re_autolink.findall(text))
    text = re_autolink.sub('', text)

    # 4. referencia definíció
    stats['refdef'] = len(re_refdef.findall(text))
    text = re_refdef.sub('', text)

    # 5. bare https/http
    stats['bare_https'] = len(re_bare_https.findall(text))
    text = re_bare_https.sub('', text)

    stats['bare_ftp'] = len(re_bare_ftp.findall(text))
    text = re_bare_ftp.sub('', text)

    # 6. www.
    stats['bare_www'] = len(re_bare_www.findall(text))
    text = re_bare_www.sub('', text)

    # 7. opcionális citation
    if REMOVE_CITATION_MARKERS:
        stats['citation'] = len(re_citation.findall(text))
        text = re_citation.sub('', text)
    else:
        stats['citation'] = 0

    # 8. maradék üres []
    # először számoljuk, utána töröljük (ne számoljuk duplán)
    stats['empty_brackets'] = len(re_empty_brackets.findall(text))
    text = re_empty_brackets.sub('', text)

    # 9. takarítás: ha frontmatter url: "" maradt üres idézőjellel, hagyjuk, de ha url:  és utána semmi, hagyjuk.
    # Több egymás utáni üres zárójel utáni dupla space tisztítás nem kötelező, de csinálunk egy enyhe normalizálást:
    # - ne hagyjunk "url: """ duplát? hagyjuk.
    # - távolítsuk el a sor végén maradt "()" üres zárójeleket ha lennének
    text = re.sub(r'\(\s*\)', '', text)

    # 10. ha maradt magában álló "[]" már töröltük, de lehet "![]( )" maradékot már töröltük

    return text, stats

def process_file(path: pathlib.Path):
    print(f"\n=== Feldolgozás: {path} ===")
    raw = path.read_text(encoding='utf-8', errors='ignore')
    orig_lines = raw.count('\n')+1
    orig_chars = len(raw)
    orig_urls = len(re_bare_https.findall(raw)) + len(re_bare_www.findall(raw))
    print(f"Eredeti: {orig_lines} sor, {orig_chars} karakter, ~{orig_urls} bare url előzetes")
    # előzetes markdown szám
    print(f"  image markdown előzetes: {len(re_image.findall(raw))}")
    print(f"  md link előzetes: {len(re_md_link.findall(raw))}")

    cleaned, stats = clean_text(raw)

    # stat kiírás
    print("Törölt elemek:")
    for k,v in stats.items():
        print(f"  {k}: {v}")

    new_urls = len(re_bare_https.findall(cleaned)) + len(re_bare_www.findall(cleaned))
    new_md = len(re_md_link.findall(cleaned))
    new_img = len(re_image.findall(cleaned))
    print(f"Maradék ellenőrzés: bare url={new_urls}, md_link={new_md}, image={new_img} (mind 0 kell legyen)")

    # írjuk vissza
    path.write_text(cleaned, encoding='utf-8')
    print(f"Elmentve: {path}  új méret: {len(cleaned)} karakter ({orig_chars - len(cleaned)} karakter törölve)")
    # méret csökkenés
    return stats

def main():
    # keresünk minden md fájlt a repo rootban
    root = pathlib.Path('.')
    md_files = list(root.glob('*.md')) + list(root.glob('**/*.md'))
    # deduplicate
    md_files = sorted(set(md_files))
    if not md_files:
        print("Nincs md fájl")
        sys.exit(0)
    print(f"Talált md fájlok: {md_files}")
    total = {}
    for f in md_files:
        # skip ha nem file
        if not f.is_file():
            continue
        stats = process_file(f)
        for k,v in stats.items():
            total[k] = total.get(k,0)+v
    print("\n=== ÖSSZESÍTÉS ===")
    for k,v in total.items():
        print(f"{k}: {v}")
    print("Kész.")

if __name__ == '__main__':
    main()
