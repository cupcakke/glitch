#!/usr/bin/env python3
# Aggresszív tisztítás: a normál URL-eken felül törli a perplexity citation markereket (police+1) és a puszta domaineket is (police.hu)
import re, pathlib
KEEP_LINK_TEXT = True
re_image = re.compile(r'!\[[^\]]*\]\([^)]+\)')
re_md_link = re.compile(r'\[([^\]]*)\]\(([^)]+)\)')
re_bare_https = re.compile(r'https?://[^\s\)\]\}\"\',<>`]+')
re_bare_www = re.compile(r'www\.[^\s\)\]\}\"\',<>`]+')
re_citation = re.compile(r'[a-zA-Z0-9\.\-]*\+[0-9]+')
re_naked_domain = re.compile(r'\b(?:[a-z0-9-]+\.)+(?:hu|com|org|net|io|ai|report|eu|gov\.hu|info|co\.hu)\b(?:/[^\s\)\]\"]*)?', flags=re.I)
re_empty = re.compile(r'\[\]')

p = pathlib.Path("www.perplexity.ai_search_105b18c1-1b27-43d7-a267-30b676524417.md")
# visszaállítjuk eredetit git-ből egy tmp-hez, hogy megmutassuk mi lenne aggresszíven
import subprocess
# stat jelenlegi (már tisztított) fájlon
t = p.read_text(encoding='utf-8', errors='ignore')
print(f"Jelenlegi (normál tisztított) méret: {len(t)} char, citation: {len(re_citation.findall(t))}, naked domain: {len(re_naked_domain.findall(t))}")
# Ha futtatnánk aggresszívan, mennyi lenne?
# szimuláció:
txt = t
txt = re_citation.sub('', txt)
txt = re_naked_domain.sub('', txt)
txt = re_empty.sub('', txt)
print(f"Aggresszív után méret: {len(txt)} char, citation maradék: {len(re_citation.findall(txt))}, naked domain maradék: {len(re_naked_domain.findall(txt))}")
print("Példa citation találatok (normál):", re_citation.findall(t)[:10])
print("Példa naked domain (normál):", re_naked_domain.findall(t)[:10])
