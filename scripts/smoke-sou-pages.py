"""Browser checks against the built site, or the real public deployment with --live."""
import functools
import http.server
import threading
import tempfile
import pathlib
import sys
import time
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

def verify(base):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, height in [(1280, 900), (390, 844)]:
            page = browser.new_page(viewport={'width': width, 'height': height}, is_mobile=width < 500, has_touch=width < 500)
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            def go(route, selector):
                page.goto(base + route, wait_until='domcontentloaded', timeout=40000)
                page.locator(selector).first.wait_for(timeout=30000)
                assert not page.get_by_text('Reload latest version', exact=True).count(), route
                assert not page.get_by_text('Kokoro', exact=False).count(), route
                assert not page.locator('.sou-study-bookmarks').count(), route
            for route, selector in [
                ('#/courses?social', '.rl-unit-picker'),
                ('#/foundation/tongue-intro/study', '.ln-navigation a[rel=next][href="#/social/1/study"]'),
                ('#/social/1/study', '.sfv5-page .ip-lesson-goal'),
                ('#/social/1/practice', '.sfv5-page .ip-lesson-goal'),
                ('#/lesson/98/study/01', '.vl-detail-page'),
                ('#/courses?foundation', '.aw-library-page'),
                ('#/saved', '.aw-library-page'),
            ]:
                go(route, selector)
                print('Verified', width, route, flush=True)
            go('#/social/10/study', '#sec-01.ar-section-heading')
            assert not page.locator('.ar-section-head-art, .ar-section-heading.has-inline-scene').count()
            assert page.locator('#sec-01 .ar-section-heading-copy h2').is_visible()
            assert page.locator('#sec-01 .ar-section-heading-copy p').is_visible()
            print('Verified text-only section headings', width, flush=True)
            for route in ['#/foundation/sounds/study', '#/foundation/tongue-intro/study', '#/social/4/study', '#/social/7/study']:
                go(route, '.ln-footer .ln-navigation')
                metrics = page.evaluate("""async () => {
                  const viewport = document.querySelector('.aw-viewport');
                  const footer = document.querySelector('.ln-footer');
                  viewport.scrollTo({top: viewport.scrollHeight, behavior:'instant'});
                  window.scrollTo({top: document.documentElement.scrollHeight, behavior:'instant'});
                  await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
                  const doc = document.scrollingElement;
                  return {
                    documentScroll: window.scrollY,
                    documentOverflow: doc.scrollHeight - doc.clientHeight,
                    scrollable: viewport.scrollHeight > viewport.clientHeight,
                    footerGap: viewport.getBoundingClientRect().bottom - footer.getBoundingClientRect().bottom,
                    remaining: viewport.scrollHeight - viewport.clientHeight - viewport.scrollTop,
                    overscroll: getComputedStyle(viewport).overscrollBehaviorY
                  };
                }""")
                print('Scroll geometry', width, route, metrics, flush=True)
                assert metrics['documentScroll'] <= 1 and metrics['documentOverflow'] <= 1, (route, metrics)
                assert metrics['overscroll'] == 'none', (route, metrics)
                if metrics['scrollable']:
                    assert abs(metrics['remaining']) <= 2, (route, metrics)
                    assert -2 <= metrics['footerGap'] <= 36, (route, metrics)
            go('#/foundation/tongue-intro/study', '.ln-navigation a[rel=next]')
            page.locator('.ln-navigation a[rel=next]').click()
            page.wait_for_url(lambda url: urlsplit(url).fragment == '/social/1/study', timeout=20000)
            page.locator('.sfv5-page .ip-lesson-goal').first.wait_for(timeout=30000)
            go('#/lesson/34/study', '.rl-unit-picker')
            assert not errors, errors
            page.close()
        browser.close()

if '--live' in sys.argv:
    verify('https://thisizkavi-lab.github.io/sou/?audit=' + str(int(time.time())))
else:
    with tempfile.TemporaryDirectory() as temp:
        pathlib.Path(temp, 'sou').symlink_to(pathlib.Path('dist').resolve(), target_is_directory=True)
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=temp))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            verify(f'http://127.0.0.1:{server.server_port}/sou/')
        finally:
            server.shutdown()
