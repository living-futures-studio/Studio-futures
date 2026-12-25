"""Run: python test_handoff.py (Playwright + Chromium installed)."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

URL = Path(__file__).with_name("index.html").resolve().as_uri()
checks = 0
def check(condition, description):
    global checks
    assert condition, description
    checks += 1

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None, args=["--no-sandbox"])
    for width in (1280, 390, 320):
        page = browser.new_page(viewport={"width": width, "height": 850}, device_scale_factor=1, has_touch=width<500, is_mobile=width<500)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL)
        check(page.title().startswith("Before the conclusion"), f"{width}: document loads")
        check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{width}: no horizontal overflow")
        check(page.locator("button, .option").evaluate_all("(els) => els.every(e=>e.getBoundingClientRect().height >= 44)"), f"{width}: controls at least 44 CSS px high")
        check(page.locator("main").count()==1 and page.locator("h1").count()==1 and page.locator("fieldset legend").count()==1, f"{width}: structure")
        check(page.locator("#feedback").get_attribute("role")=="status" and page.locator("#feedback").get_attribute("aria-live")=="polite", f"{width}: status semantics")
        page.get_by_role("button", name="Check conclusion").click()
        check("Choose a conclusion" in page.locator("#feedback").inner_text(), f"{width}: empty answer feedback")
        record = page.locator("#record").inner_text()
        for key, name in (("kit","Kit"),("luis","Luis"),("nora","Nora")):
            page.locator(f'[data-perspective="{key}"]').click()
            check(page.locator("#lens").inner_text().startswith(name), f"{width}: perspective {key}")
            check(page.locator("#record").inner_text()==record, f"{width}: perspective does not change evidence")
            check(page.locator('[data-perspective][aria-pressed="true"]').count()==1, f"{width}: one selected perspective")
        for stage, expected in (("initial","unknown"),("confirmed","confirmed")):
            page.locator(f'[data-stage="{stage}"]').click()
            check(page.locator('input[name="verdict"]:checked').count()==0 and page.locator("#feedback").inner_text()=="", f"{width}: stage resets answer")
            check(page.locator('[data-stage][aria-pressed="true"]').count()==1, f"{width}: one stage")
            for answer in ("confirmed","unknown","absent"):
                page.locator(f'input[value="{answer}"]').check()
                page.get_by_role("button", name="Check conclusion").click()
                result = page.locator("#feedback").inner_text()
                check(result.startswith("Supported.") == (answer == expected), f"{width}: {stage}/{answer}: {result}")
            check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{width}: no overflow after feedback")
        page.locator('[data-perspective="kit"]').focus()
        page.keyboard.press("Tab")
        check(page.locator('[data-perspective="luis"]').evaluate("(el)=>document.activeElement===el"), f"{width}: keyboard tab")
        page.keyboard.press("Space")
        check(page.locator('[data-perspective="luis"]').get_attribute("aria-pressed")=="true", f"{width}: keyboard activation")
        check(page.locator("#sources-title").count()==1 and page.locator(".source-list a[href^='https://']").count()==5, f"{width}: linked sources")
        check(not errors, f"{width}: no JS errors")
        page.close()
    browser.close()

def lum(hexcolor):
    values=[int(hexcolor[i:i+2],16)/255 for i in (0,2,4)]
    adjusted=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(v*w for v,w in zip(adjusted,(.2126,.7152,.0722)))
for fg,bg in [("202c28","f8f5ec"),("47584f","f8f5ec"),("ffffff","234d3c"),("234d3c","e2eee3"),("204f3c","fffdf8"),("204f3c","f8f5ec")]:
    high,low=sorted((lum(fg),lum(bg)),reverse=True)
    ratio=(high+.05)/(low+.05)
    check(ratio>=4.5,f"contrast {fg}/{bg}: {ratio:.2f}")
    print(f"Contrast #{fg} on #{bg}: {ratio:.2f}:1")
print(f"PASS: {checks} assertions; three Chromium viewports; no live site changes.")
