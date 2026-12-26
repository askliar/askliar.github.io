"""Build Markdown articles and return their links for the Writing section."""

import re
from datetime import date
from html import escape
from string import Template

from markdown import markdown


def build_posts(root, dist, css):
    template = Template((root / 'src/post.html').read_text(encoding='utf-8'))
    entries = []
    for path in sorted((root / 'content/posts').glob('*.md'), reverse=True):
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*', path.stem):
            raise ValueError(f'{path.name} must follow YYYY-MM-DD-slug.md')
        published = date.fromisoformat(path.stem[:10])
        heading, _, body = path.read_text(encoding='utf-8').partition('\n')
        if not heading.startswith('# ') or not heading[2:].strip():
            raise ValueError(f'Start {path.name} with # and a plain text title')
        title = escape(heading[2:].strip())
        timestamp = f'<time datetime="{published}">{published.day} {published:%B %Y}</time>'
        url = f'posts/{path.stem}.html'
        page = template.substitute(css=css, title=title, timestamp=timestamp,
                                   body=markdown(body, extensions=['fenced_code']))
        (dist / 'posts').mkdir(exist_ok=True)
        (dist / url).write_text(page, encoding='utf-8')
        entries.append(
            f'<article><div class="role">{timestamp}<span>Blog post</span></div>\n'
            f'<div><h3><a href="{url}">{title}</a></h3></div></article>\n'
        )
    return ''.join(entries)
