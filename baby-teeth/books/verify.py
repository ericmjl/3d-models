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
        for f in Path('.').glob('*.html'):
            page.goto('https://local.test/books/'+f.name)
            print(w,f,flush=True)
            for i in [1,0]:
                page.locator('[data-kind=theme]').nth(i).click()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                if f.stem=='index':continue
                for j in [1,2,0,3]:
                    page.locator('[data-kind=mode]').nth(j).click()
                    page.wait_for_function('Array.from(document.images).every(i=>i.naturalWidth>0)',timeout=4000)
                page.wait_for_function("document.querySelector('#step')?.textContent.length>0",timeout=5000)
                page.locator('#travel').press('End')
                page.locator('#inside').click()
                page.locator('#reset').click()
                if i==0:
                    page.screenshot(path=f'work/{w}-{f.stem}.png',full_page=True)
                    if w==1260:
                        doc=pdf.open(stream=page.pdf(),filetype='pdf')
                        assert len(doc)==1 and any(abs(d["rect"].width*25.4/72-50)<.1 for d in doc[0].get_drawings())
    assert not errors,errors
    print('checks passed')
