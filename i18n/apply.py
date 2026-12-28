"""Puts the language toggle and translations into pages:  python i18n/apply.py page.html ...
Run it again after replacing a page. It lists any visible text that has no translation."""
import json, os, re, sys
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__))
STRINGS = json.load(open(os.path.join(HERE, "strings.json"), encoding="utf8"))
CSS = """.langs{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-left:18px}.langs label{display:flex;align-items:center;gap:6px;margin:0;font:600 15px system-ui,sans-serif;color:var(--dim)}main>.langs{justify-content:flex-end;margin:0 0 12px}
.langs select,.langs label select{font:600 15px system-ui,sans-serif;color:var(--ink);background:var(--bg);border:1px solid color-mix(in srgb,var(--dim) 55%,transparent);border-radius:8px;padding:5px 8px;cursor:pointer}
:root:lang(zh-Hans){--d:"Barlow Condensed","Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;--b:Barlow,"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif}
:root:lang(zh-Hant){--d:"Barlow Condensed","Microsoft JhengHei","PingFang TC","Noto Sans CJK TC",sans-serif;--b:Barlow,"Microsoft JhengHei","PingFang TC","Noto Sans CJK TC",sans-serif}
:root:lang(ja){--d:"Barlow Condensed","Yu Gothic UI",Meiryo,"Hiragino Sans","Noto Sans CJK JP",sans-serif;--b:Barlow,"Yu Gothic UI",Meiryo,"Hiragino Sans","Noto Sans CJK JP",sans-serif}
:root:lang(vi){--d:"Barlow Condensed","Segoe UI",system-ui,sans-serif;--b:Barlow,"Segoe UI",system-ui,sans-serif}
:root:lang(ko){--d:"Barlow Condensed","Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif;--b:Barlow,"Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif}
:root:lang(ru),:root:lang(uk){--d:"Barlow Condensed","Segoe UI",system-ui,sans-serif;--b:Barlow,"Segoe UI",system-ui,sans-serif}
h1:lang(ja),h2:lang(ja),h3:lang(ja),h1:lang(zh),h2:lang(zh),h3:lang(zh),h1:lang(ko),h2:lang(ko),h3:lang(ko){line-height:1.3}"""

class Text(HTMLParser):
    def __init__(self): super().__init__(); self.skip, self.found = 0, []
    def handle_starttag(self, t, a):
        self.skip += t in ("script", "style")
        self.found += [v for k, v in a if k in ("alt", "aria-label") and v]
    def handle_endtag(self, t): self.skip -= t in ("script", "style")
    def handle_data(self, d):
        if not self.skip and re.search("[A-Za-z]{2}", d): self.found.append(d)

assert all(len(v) == 13 and all(v) for v in STRINGS.values())
for path in sys.argv[1:]:
    page = open(path, encoding="utf8").read()
    page = re.sub(r"<!--i18n-->.*?<!--/i18n-->\n?", "", page, flags=re.S)
    p = Text(); p.feed(page)
    themes = "" if 'id="palette"' in page else open(os.path.join(HERE, "themes.css"), encoding="utf8").read()
    missing = sorted({" ".join(s.split()) for s in p.found} - set(STRINGS))
    data = json.dumps(STRINGS, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    block = f"<!--i18n--><style>{CSS}\n{themes}</style><script>(function(){{const STRINGS={data};\n{open(os.path.join(HERE, 'engine.js'), encoding='utf8').read()}}})()</script><!--/i18n-->\n"
    assert page.count("</body>") == 1
    open(path, "w", encoding="utf8").write(page.replace("</body>", block + "</body>"))
    print(path, "missing:", missing or "none")
