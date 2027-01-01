"""Optional Playwright smoke test. Start the static HTTP server first."""
import os
from playwright.sync_api import sync_playwright
from pathlib import Path

URL=os.getenv("FVL_URL","http://127.0.0.1:8765/")
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH") or None,args=["--no-sandbox"])
    for size in ((1440,900),(390,844)):
        page=browser.new_page(viewport={"width":size[0],"height":size[1]},is_mobile=size[0]<500,has_touch=size[0]<500)
        errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(URL);page.wait_for_selector("#model-status.ready")
        assert page.locator("#predict").is_disabled()
        box=page.locator("#pad").bounding_box()
        def draw(points):
            x,y=points[0];page.mouse.move(box["x"]+x*box["width"],box["y"]+y*box["height"]);page.mouse.down()
            for x,y in points[1:]:page.mouse.move(box["x"]+x*box["width"],box["y"]+y*box["height"],steps=8)
            page.mouse.up()
        draw([(.48,.23),(.42,.30),(.51,.23),(.51,.79)])
        page.wait_for_function("document.querySelector('#digit-value').textContent !== '—'")
        print(size,"draw 1 predicted",page.locator("#digit-value").inner_text(),page.locator("#confidence").inner_text())
        assert page.locator("#digit-value").inner_text()=="1"
        assert not page.locator("#predict").is_disabled()
        assert page.locator(".bar").count()==10
        page.locator("#predict").click()
        page.screenshot(path=f"/tmp/fvl-{size[0]}.png",full_page=True)
        page.locator("#undo").click();assert page.locator("#predict").is_disabled()
        draw([(.3,.3),(.5,.2),(.7,.3),(.65,.5),(.3,.77),(.72,.77)])
        print(size,"draw 2 predicted",page.locator("#digit-value").inner_text(),page.locator("#confidence").inner_text())
        page.locator("#clear").click();assert page.locator("#digit-value").inner_text()=="—"
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        assert page.locator(".samples img").evaluate_all("imgs=>imgs.every(i=>i.complete&&i.naturalWidth===256)")
        assert not errors,errors
        page.close()
    browser.close()
