#!/usr/bin/env python3
import re, pathlib

path = pathlib.Path("www.perplexity.ai_search_105b18c1-1b27-43d7-a267-30b676524417.md")
text = path.read_text(encoding='utf-8', errors='ignore')
orig_len = len(text)
print(f"Eredeti meret: {orig_len} char, sorok: {text.count(chr(10))+1}")

# Karakterek amiket torlunk: _ - ‘ ’ ' ` * # < > [ ] { }
# A felhasználó listája: _-‘`*#&lt;&gt;[]{}
# &lt; és &gt; az < és > HTML kódja, tehát < >
# Plusz érdemes a sima ' (U+0027) és ’ (U+2019) mindkettőt törölni, mert mindkettő aposztróf
chars_to_remove = ["_", "-", "‘", "’", "'", "`", "*", "#", "<", ">", "[", "]", "{", "}"]
# Ellenőrzés: van-e még `´` (U+00B4) - nem kell, de nem árt
# Létrehozzuk a translate táblát
remove_set = set(chars_to_remove)
print(f"Törlendő karakterek: {chars_to_remove} (összesen {len(remove_set)} féle)")

# Számoljuk előtte
stats = {}
for c in chars_to_remove:
    cnt = text.count(c)
    stats[c] = cnt
    print(f"  '{c}' U+{ord(c):04X}: {cnt} db")

total_before = sum(stats.values())
print(f"Összes törlendő: {total_before} db")

# Törlés: egyszerű str.translate vagy replace
# Használjunk translate-t gyorsaság miatt
trans = str.maketrans('', '', ''.join(remove_set))
cleaned = text.translate(trans)

# Alternatíva: regex, de translate gyorsabb nagy fájlra
# Ellenőrzés utána
for c in chars_to_remove:
    cnt_after = cleaned.count(c)
    if cnt_after != 0:
        print(f"FIGYELEM: '{c}' maradt {cnt_after} db")
    else:
        print(f"OK: '{c}' 0 db maradt")

print(f"Uj meret: {len(cleaned)} char, kulonbseg: {orig_len - len(cleaned)} char (-{orig_len - len(cleaned)})")
print(f"Csokkenes: {total_before} karakter torolve (várhatóan {orig_len - len(cleaned)} kell legyen)")

# Mentés
path.write_text(cleaned, encoding='utf-8')
print(f"Elmentve: {path}")

# Végső ellenőrzés minták
print("\n--- minta fejlec torles utan ---")
print(cleaned[:500])
print("\n--- minta 10 sor ---")
for i, line in enumerate(cleaned.splitlines()[:30]):
    if i < 20:
        print(f"{i+1}: {line[:150]}")
