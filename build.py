"""Build askliar.dev into dist/ from this checkout."""
import base64
import json
from html import escape
import shutil
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from posts import build_posts

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'


def asset(name):
    path = ROOT / 'assets' / name
    mime = {'.woff2': 'font/woff2', '.webp': 'image/webp', '.png': 'image/png'}
    return f'data:{mime[path.suffix]};base64,' + base64.b64encode(path.read_bytes()).decode()


def inline(text):
    """Escape text inside HTML in a JavaScript template literal."""
    return escape(text).replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')


def build():
    # CSS selectors such as {#s3 ...} must stay literal.
    templates = Environment(loader=FileSystemLoader(ROOT / 'src'),
                            autoescape=select_autoescape(['html']),
                            comment_start_string='{##', undefined=StrictUndefined)
    templates.globals['asset'] = asset
    templates.filters['inline'] = inline
    css = templates.get_template('style.css').render()
    papers = json.loads((ROOT / 'content/publications.json').read_text(encoding='utf-8'))
    work = json.loads((ROOT / 'content/work.json').read_text(encoding='utf-8'))
    icons = []
    for paper in papers:
        sketch = ROOT / 'src/sketches' / paper['sketch']
        paper['svg'] = sketch.read_text(encoding='utf-8').strip()
        icons.append([paper['short_title'], paper['caption'], paper['icon_path']])
    scripts = templates.get_template('scripts.js').render(
        current=work[0], icons=json.dumps(icons, ensure_ascii=False).replace('<', r'\u003c'))
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / 'public', DIST)
    html = templates.get_template('index.html').render(
        favicon=quote((ROOT / 'assets/favicon.svg').read_text(encoding='utf-8')),
        css=css, scripts=scripts, papers=papers, work=work,
        posts=build_posts(ROOT, DIST, css))
    (DIST / 'index.html').write_text(html + '\n', encoding='utf-8')

    # Add privacy-first analytics to every generated HTML page.
    analytics = """<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "2b165e1032f4483fb21abf2cbaf1ee26"}'></script><!-- End Cloudflare Web Analytics -->"""
    for page in DIST.rglob('*.html'):
        content = page.read_text(encoding='utf-8')
        if '</body>' in content and 'static.cloudflareinsights.com/beacon.min.js' not in content:
            page.write_text(content.replace('</body>', analytics + '\n</body>', 1), encoding='utf-8')


if __name__ == '__main__':
    build()
