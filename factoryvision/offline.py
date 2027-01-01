"""Build a single offline Vision Studio HTML file from checked-in assets."""
import argparse,base64,json
from pathlib import Path

def build(web="web",output="vision_studio.html"):
    root=Path(web);html=(root/"index.html").read_text(encoding="utf-8")
    css=(root/"style.css").read_text(encoding="utf-8")
    js=(root/"app.js").read_text(encoding="utf-8")
    model=json.loads((root/"model.json").read_text());metrics=json.loads((root/"metrics.json").read_text())
    def embedded(name,obj):
        # JSON is numeric/controlled metadata; escape '<' to prevent script termination.
        data=json.dumps(obj,separators=(",",":")).replace("<","\\u003c")
        return f'<script id="embedded-{name}" type="application/json">{data}</script>'
    html=html.replace('<link rel="stylesheet" href="style.css"><script defer src="app.js"></script>',"<style>"+css+"</style>")
    for img in sorted((root/"assets").glob("*.png")):
        data=base64.b64encode(img.read_bytes()).decode("ascii")
        html=html.replace(f'src="assets/{img.name}"',f'src="data:image/png;base64,{data}"')
    html=html.replace("</body>",embedded("model",model)+embedded("metrics",metrics)+"<script>"+js+"</script></body>")
    Path(output).write_text(html,encoding="utf-8")
    return output

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",default="vision_studio.html");p.add_argument("--web",default="web");a=p.parse_args();print(build(a.web,a.output))
