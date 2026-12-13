import functools, http.server, threading, tempfile, pathlib
from playwright.sync_api import sync_playwright
with tempfile.TemporaryDirectory() as temp:
    pathlib.Path(temp, 'sou').symlink_to(pathlib.Path('dist').resolve(), target_is_directory=True)
    server = http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=temp))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/sou/'
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda error: errors.append(str(error)))
        for route,selector in [('#/courses?social','.rl-unit-picker'),('#/foundation/tongue-intro/study','.ln-navigation a[rel=next][href="#/social/1/study"]'),('#/social/1/study','.sfv5-page .ip-lesson-goal'),('#/social/1/practice','.sfv5-page .ip-lesson-goal'),('#/lesson/98/study/01','.vl-detail-page'),('#/courses?foundation','.aw-library-page'),('#/saved','.aw-library-page')]:
            page.goto(base+route)
            page.locator(selector).first.wait_for(timeout=30000)
            assert not page.get_by_text('Reload latest version',exact=True).count(),route
            assert not page.get_by_text('Kokoro',exact=False).count(),route
            print('Verified',route)
        page.goto(base+'#/foundation/tongue-intro/study')
        page.locator('.ln-navigation a[rel=next]').click()
        page.wait_for_url('**/#/social/1/study')
        page.locator('.sfv5-page .ip-lesson-goal').first.wait_for(timeout=30000)
        page.goto(base+'#/lesson/34/study')
        page.locator('.rl-unit-picker').first.wait_for(timeout=30000)
        assert not errors,errors
        browser.close()
    server.shutdown()
