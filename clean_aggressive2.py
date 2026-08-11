#!/usr/bin/env python3
import re, pathlib

path = pathlib.Path("www.perplexity.ai_search_105b18c1-1b27-43d7-a267-30b676524417.md")
text = path.read_text(encoding='utf-8', errors='ignore')
orig_len = len(text)
print(f"Eredeti (normal tisztitott) meret: {orig_len} char, sorok: {text.count(chr(10))+1}")

stats = {}

# 1. Citation plus
re_cite_plus2 = re.compile(r'[A-Za-z0-9][A-Za-z0-9\.\-]*\+[0-9]+\b')
citations = re_cite_plus2.findall(text)
stats['citation_plus'] = len(citations)
print(f"Talalt citation plus: {stats['citation_plus']} pelda: {citations[:15]}")
text = re_cite_plus2.sub('', text)

# 2. net.jogtar plusz nelkul
re_netjogtar = re.compile(r'\bnet\.jogtar\b', flags=re.I)
netjogtar = re_netjogtar.findall(text)
stats['net_jogtar'] = len(netjogtar)
print(f"net.jogtar (plusz nelkul): {stats['net_jogtar']}")
text = re_netjogtar.sub('', text)

# 3. Email cimek
re_email = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
emails = re_email.findall(text)
stats['emails'] = len(emails)
print(f"Email cimek: {stats['emails']} pelda: {emails[:10]}")
text = re_email.sub('', text)

# 4. Naked domainek
re_naked = re.compile(r'\b(?:[a-z0-9-]+\.)+(?:hu|com|org|net|info|eu|report|ai|gov\.hu|co\.hu|de|ro|io)\b(?:/[^\s\)\]\",<>]*)?', flags=re.I)
nakeds_iter = list(re_naked.finditer(text))
stats['naked_domains'] = len(nakeds_iter)
print(f"Naked domainek: {stats['naked_domains']} pelda: {[m.group(0) for m in nakeds_iter[:15]]}")
for m in nakeds_iter[:5]:
    idx=m.start()
    ctx=text[max(0,idx-60):idx+60].replace('\n',' ')
    print(f"  '{m.group(0)}' ctx: ...{ctx}...")
text = re_naked.sub('', text)

# 5. Takaritas
text = re.sub(r' {2,}', ' ', text)
text = re.sub(r' \.', '.', text)
text = re.sub(r'\[\]', '', text)

# 6. Ellenorzes
re_check_cite = re.compile(r'[A-Za-z0-9][A-Za-z0-9\.\-]*\+[0-9]+\b')
re_check_naked = re.compile(r'\b(?:[a-z0-9-]+\.)+(?:hu|com|org|net|info|eu|report|ai|gov\.hu)\b', flags=re.I)
re_check_email = re.compile(r'@')
check_cite = len(re_check_cite.findall(text))
check_naked = re_check_naked.findall(text)
check_email = len(re_check_email.findall(text))
https_remain = len(re.findall(r'https?://', text))
www_remain = len(re.findall(r'www\.', text))
print(f"Maradek citation: {check_cite}")
print(f"Maradek naked: {len(check_naked)} pelda: {check_naked[:10]}")
print(f"Maradek email @: {check_email}")
print(f"Maradek https: {https_remain}")
print(f"Maradek www: {www_remain}")

path.write_text(text, encoding='utf-8')
print(f"Uj meret: {len(text)} char, kulonbseg: {orig_len - len(text)} char torolve")
print(f"Stat: {stats}")
