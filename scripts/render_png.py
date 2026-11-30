"""Render one set's card pages to PNG, as the project did (its scripts/alt_member_dossier_x_capture.py, same settings: Chromium through
Playwright, 430 CSS px wide, device scale 3, so 1,290 px; height measured from the page; a page wider than 430 px stops the run).

    python3 scripts/render_png.py <set folder>        e.g. data/congress/research/money-trace-20261126/special/huang-hearings/banking

Reads <set>/build/jobs.json (paths as the project wrote them; mapped to this folder), writes the PNGs and <set>/build/capture.json.
Needs: pip install playwright==1.62.0 && playwright install chromium; the fonts the pages name: Inter (fonts-inter, at
/usr/share/fonts/opentype/inter/) and Noto Serif (fonts-noto-core). PNG bytes differ between machines; their sizes should not."""
import json, sys
from pathlib import Path

PROJ = '/mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/'


def local(p, sd):
    return Path(str(sd.parent) + '/' + p[len(PROJ):]) if p.startswith(PROJ) else Path(p)


def main(argv):
    from playwright.sync_api import sync_playwright
    sd = Path(argv[0]).resolve()
    jobs = json.loads((sd / 'build' / 'jobs.json').read_text(encoding='utf-8'))
    out = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for job in jobs:
            html, png = local(job['html'], sd), local(job['png'], sd)
            width, height, scale = int(job['width']), job.get('height'), float(job.get('scale', 3))
            page = browser.new_page(viewport={'width': width, 'height': int(height or 900)}, device_scale_factor=scale)
            page.goto(html.resolve().as_uri(), wait_until='networkidle')
            page.evaluate('document.fonts.ready')
            m = page.evaluate('({w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight,'
                              ' bh: Math.ceil(document.body.getBoundingClientRect().height)})')
            if m['w'] > width:
                raise RuntimeError(f'{html}: sideways overflow {m} width={width}')
            if height and m['h'] > int(height):
                raise RuntimeError(f'{html}: content {m} taller than fixed height {height}')
            final_h = int(height) if height else int(m['bh'])
            page.set_viewport_size({'width': width, 'height': final_h})
            page.screenshot(path=str(png), clip={'x': 0, 'y': 0, 'width': width, 'height': final_h})
            page.close()
            out.append({'png': job['png'], 'css_w': width, 'css_h': final_h, 'px_w': round(width * scale), 'px_h': round(final_h * scale)})
        browser.close()
    (sd / 'build' / 'capture.json').write_text(json.dumps(out), encoding='utf-8')
    print(f'render_png: {len(out)} cards, {sd.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
