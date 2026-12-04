#!/usr/bin/env python3
"""Сборка приложения: web/index.html (исходник) -> app/src/main/assets/index.html (сжатый и запутанный код).
© 2026 Стразия (Strazia). Все права защищены.
Запуск: python3 tools/build_web.py [путь к esbuild]
"""
import os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'web', 'index.html')
OUT = os.path.join(ROOT, 'app', 'src', 'main', 'assets', 'index.html')
ESBUILD = sys.argv[1] if len(sys.argv) > 1 else 'esbuild'

html = open(SRC, encoding='utf-8').read()
m = re.search(r'<script>\n(.*)\n</script>', html, re.S)
js = m.group(1)
with tempfile.TemporaryDirectory() as d:
    src = os.path.join(d, 'app.js')
    open(src, 'w', encoding='utf-8').write(js)
    out = subprocess.run([ESBUILD, src, '--minify', '--target=chrome90', '--charset=utf8',
                          '--legal-comments=none'], capture_output=True, text=True, check=True).stdout
banner = '/* © 2026 Стразия (Strazia). Все права защищены. Копирование, изменение и распространение без разрешения запрещены. */\n'
css_min = lambda c: re.sub(r'\s*\n\s*', '', re.sub(r'/\*.*?\*/', '', c, flags=re.S))
head = re.sub(r'<style>(.*?)</style>', lambda x: '<style>' + css_min(x.group(1)) + '</style>', html[:m.start()], flags=re.S)
head = re.sub(r'<!--.*?-->', '', head, flags=re.S)
result = head + '<script>' + banner + out.strip() + '</script>' + html[m.end():]
open(OUT, 'w', encoding='utf-8').write(result)
print(f'OK: {len(html)//1024} КБ -> {len(result)//1024} КБ')
