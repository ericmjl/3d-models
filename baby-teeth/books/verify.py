# /// script
# dependencies = ["playwright==1.57.0","pymupdf","trimesh","networkx"]
# ///
from pathlib import Path
from playwright.sync_api import sync_playwright
import pymupdf as pdf
from urllib.parse import urlsplit
from zipfile import ZipFile
from io import BytesIO
import trimesh
for archive in Path(".").glob("*.zip"):
    with ZipFile(archive) as parts:
        assert set(parts.namelist())=={"1x-book.stl","1x-cover.stl","1x-shelf.stl"}
        for name in parts.namelist():
            mesh=trimesh.load_mesh(BytesIO(parts.read(name)),file_type="stl")
            assert mesh.is_volume and len(mesh.split(only_watertight=False))==1
with sync_playwright() as p:
    browser=p.chromium.launch(args=['--enable-unsafe-swiftshader'])
    page=browser.new_page()
    errors=[]
    def route(r):
        path=Path('..')/urlsplit(r.request.url).path.lstrip('/')
        if path.is_file():
            r.fulfill(path=path)
        else:
            print(path,'missing')
            r.abort()
    page.route('https://local.test/**',route)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:print(m.text) if m.type=='error' else None)
    for w in [1260,375]:
        page.set_viewport_size(dict(width=w,height=930))
        for f in [*sorted(Path(".").glob("*.html")),Path("../library.html")]:
            url="library.html" if f.stem=="library" else "books/"+f.name
            page.goto("https://local.test/"+url)
            print(w,url,flush=True)
            count=6 if f.stem=="index" else 1
            page.wait_for_function(f'document.querySelectorAll("canvas[data-ready]").length==={count}',timeout=15000)
            assert not page.locator('img').count()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            canvas=page.locator("canvas").first
            def snapshot():
                return canvas.screenshot()
            opened=snapshot()
            page.locator('[data-end="0"]').click()
            closed=snapshot()
            assert closed!=opened
            page.locator('[data-kind=body]').last.click()
            white=snapshot()
            assert white!=closed
            canvas.press('ArrowRight')
            assert white!=snapshot()
            page.locator('.reset').first.click()
            page.locator('#travel').press('End')
            page.locator('[data-kind=theme]').last.click()
            assert 'body=white#hearts' in page.url
            if count==6:
                continue
            page.locator('#inside').click()
            page.locator('#plain').click()
            page.locator('[data-kind=mode]').last.click()
            assert page.locator('#travel').is_hidden()
            page.locator('#plain').click()
            full=snapshot()
            page.locator('[data-kind=mode]').first.click()
            assert full!=snapshot()
            assert page.locator('#travel').input_value()=='100'
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if w==1260:
                doc=pdf.open(stream=page.pdf(),filetype='pdf')
                assert len(doc)==1 and any(abs(d["rect"].width*25.4/72-50)<.1 for d in doc[0].get_drawings())
    assert not errors,errors
    print('checks passed')
