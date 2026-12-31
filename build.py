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
    umami = """<script defer src="https://cloud.umami.is/script.js" data-website-id="0ca6c852-a6ae-4a59-8143-07ebec2456e8" data-domains="askliar.dev,www.askliar.dev"></script>"""
    for page in DIST.rglob('*.html'):
        content = page.read_text(encoding='utf-8')
        if '</body>' in content and 'static.cloudflareinsights.com/beacon.min.js' not in content:
            content = content.replace('</body>', analytics + '\n</body>', 1)
        if '</head>' in content and 'cloud.umami.is/script.js' not in content:
            content = content.replace('</head>', umami + '\n</head>', 1)
        page.write_text(content, encoding='utf-8')

    # Search discovery metadata, generated alongside the published content.
    base = 'https://askliar.dev/'
    profile = {
        '@context': 'https://schema.org',
        '@type': 'ProfilePage',
        'url': base,
        'mainEntity': {
            '@type': 'Person',
            '@id': base + '#person',
            'name': 'Andrii Skliar',
            'alternateName': 'askliar',
            'url': base,
            'jobTitle': work[0]['role'],
            'worksFor': {'@type': 'Organization', 'name': work[0]['company']},
            'description': 'Research Scientist at NVIDIA, working on efficient language model inference, speculative decoding and quantization.',
            'sameAs': [
                'https://github.com/askliar',
                'https://www.linkedin.com/in/andriiskliar/',
                'https://scholar.google.com/citations?user=0wa2tjYAAAAJ',
                'https://developer.nvidia.com/blog/author/askliar/',
            ],
            'knowsAbout': ['Language model inference', 'Speculative decoding', 'Quantization', 'Mixture of experts', 'vLLM', 'FlashInfer'],
        },
    }
    home = DIST / 'index.html'
    content = home.read_text(encoding='utf-8')
    markup = '<script type="application/ld+json">' + json.dumps(profile, ensure_ascii=False).replace('<', r'\u003c') + '</script>\n'
    home.write_text(content.replace('</head>', markup + '</head>', 1), encoding='utf-8')

    # Only include canonical content pages, not the 404 page or assets.
    post_pages = sorted((DIST / 'posts').glob('*.html'))
    urls = [base] + [base + quote(p.relative_to(DIST).as_posix()) for p in post_pages]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += ''.join(f'  <url><loc>{escape(url)}</loc></url>\n' for url in urls)
    (DIST / 'sitemap.xml').write_text(sitemap + '</urlset>\n', encoding='utf-8')

    # Keep existing training-crawler policy; explicitly permit search crawlers.
    # If a custom robots.txt is added to public/, preserve its directives.
    robots = DIST / 'robots.txt'
    if not robots.exists():
        agents = ('Googlebot', 'bingbot', 'OAI-SearchBot', 'Claude-SearchBot', 'PerplexityBot')
        rules = ''.join(f'User-agent: {agent}\n' for agent in agents) + 'Allow: /\n\n'
        rules += 'User-agent: *\nDisallow:\n\n'
        robots.write_text(rules + f'Sitemap: {base}sitemap.xml\n', encoding='utf-8')

    # Optional machine-readable index; public sources only, no private details.
    llms = [
        '# Andrii Skliar', '',
        '> Research Scientist at NVIDIA. Research on efficient language models, including inference, speculative decoding and quantization.', '',
        '## Profile', '',
        f'- [Homepage]({base})',
        f'- [Background]({base}#work)',
        f'- [CV (PDF)]({base}Andrii-Skliar-CV.pdf)',
        '- [GitHub](https://github.com/askliar)',
        '- [LinkedIn](https://www.linkedin.com/in/andriiskliar/)',
        '- [Google Scholar](https://scholar.google.com/citations?user=0wa2tjYAAAAJ)',
        '- [NVIDIA Technical Blog](https://developer.nvidia.com/blog/author/askliar/)', '',
        '## Selected research', '',
    ]
    llms.extend('- [{title}]({url})'.format(**paper) for paper in papers)
    llms.extend(['', '## Open source and writing', '',
                 f'- [Open source contributions]({base}#code)',
                 f'- [Writing]({base}#writing)'])
    llms.extend(f'- [{p.stem}]({base}{quote(p.relative_to(DIST).as_posix())})' for p in post_pages)
    (DIST / 'llms.txt').write_text('\n'.join(llms) + '\n', encoding='utf-8')


if __name__ == '__main__':
    build()
