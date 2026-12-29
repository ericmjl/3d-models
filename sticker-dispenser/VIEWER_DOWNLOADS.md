# Add download / "Open in app" buttons to the viewer

Eric views out/viewer.html on his iPhone via GitHub Pages (https://ericmjl.github.io/3d-models/sticker-dispenser/out/viewer.html; files sit next to it in out/). Add a compact, kid-friendly "Get the files" control to the viewer (in tools/viewer_template.html / build_viewer.py so it survives rebuilds):

- Buttons for: the full plate (sticker_dispenser_plate.3mf), and each current part as .3mf and .stl (base, axle — whatever parts build.sh produces now; generate the list, don't hardcode stale names like hub).
- Tapping a button should give him the option to OPEN IN AN APP: use the Web Share API with a File (fetch the file relative to the page, wrap in a File with the right MIME type e.g. model/3mf or model/stl, check navigator.canShare({files}), then navigator.share({files})) so iOS/Android show the share sheet ("Open in…", Files, Bambu Handy if it registers, etc.). Fallback: a normal <a download> link. If fetch fails (e.g. opened via file://), fall back to building the STL from the geometry already embedded in the page if practical, otherwise just the download link.
- Must not cover the controls on a 390x844 phone screen; collapsible is fine.
- Rebuild with ./build.sh (or just the viewer step), confirm no console errors, and take a phone-size screenshot of the viewer with the panel open to out/viewer_downloads.png.
- Do NOT git commit or push.
