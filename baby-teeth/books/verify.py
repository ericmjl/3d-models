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
import numpy as np
from xml.etree import ElementTree as xml

# Cross-check the packaged Bambu objects against the same mesh files the viewer uses.
def modelChecks(suffix,white=False):
    with ZipFile("twist"+suffix+".zip") as archive:
        meshes={k:trimesh.load_mesh(BytesIO(archive.read("1x-"+k+".stl")),file_type="stl") for k in ["book","cover","shelf"]}
    for filename,keys in [("quarter-turn"+suffix+("-white" if white else "")+".3mf",["shelf"]+["book"]*5+["cover"]*5),
                          ("quarter-turn-test.3mf",["collar","cover"])]:
        with ZipFile(filename) as archive:
            model=xml.fromstring(archive.read("3D/3dmodel.model"))
            objects=model.findall(".//{*}object")
            assert len(objects)==len(keys)
            for obj,key in zip(objects,keys):
                vertices=np.array([[float(v.get(c)) for c in "xyz"] for v in obj.findall(".//{*}vertex")])
                faces=np.array([[int(f.get(c)) for c in ["v1","v2","v3"]] for f in obj.findall(".//{*}triangle")])
                if key=="collar":
                    ring=trimesh.Trimesh(vertices,faces)
                    assert ring.is_volume and np.allclose(ring.extents,[24,42,11])
                else:
                    source=meshes[key]
                    assert np.allclose(vertices,source.vertices-source.bounds.mean(0))
                    assert np.array_equal(faces,source.faces)

    return meshes

stars=modelChecks("")
hearts=modelChecks("-hearts")
modelChecks("-hearts",white=True)
for part in ["cover","shelf"]:
    assert np.array_equal(stars[part].vertices,hearts[part].vertices)
assert abs(stars["book"].volume-hearts["book"].volume)>200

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
            if f.stem=="twist":
                assert page.locator("aside rect").count()==20
                assert page.locator("aside polygon").count()==30
                page.locator("#plain").click()
                before=snapshot()
                page.locator("[data-kind=theme]").last.click()
                assert before!=snapshot()
                assert page.locator(".project a[download]").get_attribute("href")=="quarter-turn-hearts.3mf"
                assert page.locator(".actions a[download]").get_attribute("href")=="twist-hearts.zip"
                page.locator("[data-kind=theme]").first.click()
                page.locator("#plain").click()
                assert page.locator("a[download]").count()==3
                assert page.locator("table tbody tr").count()==3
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
            if f.stem=='twist':
                assert page.locator(".project a[download]").get_attribute("href")=="quarter-turn-hearts-white.3mf"
                assert "5 books and shelf · white" in page.locator("tbody").inner_text()
                assert "5 caps · black" in page.locator("tbody").inner_text()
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
