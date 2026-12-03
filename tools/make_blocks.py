"""Режет index.html по меткам <!-- BLOCK: name --> … <!-- /BLOCK --> в blocks/<name>.html.
Каждый блок работает сам по себе: те же шрифты и CSS, пути через <base href="../">.
Запуск: python3 tools/make_blocks.py"""
import re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / 'index.html').read_text()
head = html[:html.index('</head>')]
head = head.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="../">', 1)
(root / 'blocks').mkdir(exist_ok=True)
for name, body in re.findall(r'<!-- BLOCK: (\w+) -->\n(.*?)<!-- /BLOCK -->', html, re.S):
    title = re.sub(r'<title>.*?</title>', f'<title>Блок {name}, pdfland 01</title>', head)
    doc = f'{title}</head>\n<body>\n<main>\n{body}</main>\n</body>\n</html>\n'
    (root / 'blocks' / f'{name}.html').write_text(doc)
    print('blocks/' + name + '.html')
