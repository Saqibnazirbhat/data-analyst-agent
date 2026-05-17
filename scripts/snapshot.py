"""Headless screenshot of outputs/dashboard.html for visual QA."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / "outputs" / "dashboard.html").resolve().as_uri()
OUT = ROOT / "reference" / "dashboard_screenshot.png"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context(viewport={"width": 1680, "height": 1050},
                                        device_scale_factor=2)
        page = await ctx.new_page()
        # capture console errors
        errors = []
        page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type in ("error","warning") else None)
        await page.goto(URL, wait_until="networkidle")
        await page.wait_for_timeout(500)  # allow charts to render
        await page.screenshot(path=str(OUT), full_page=True)
        # also snapshot 2022 (no PY data)
        await page.click('button[data-year="2022"]')
        await page.wait_for_timeout(400)
        await page.screenshot(path=str(ROOT / "reference" / "dashboard_2022.png"), full_page=True)
        await browser.close()
        print(f"# wrote {OUT}")
        if errors:
            print("# console issues:")
            for e in errors:
                print(" ", e)
        else:
            print("# no console errors")

asyncio.run(main())
