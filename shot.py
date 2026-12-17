#!/usr/bin/env python3
"""用無頭 Chrome 截圖。用法：python3 shot.py <基底網址> <輸出前綴>"""
import sys, asyncio
from playwright.async_api import async_playwright
BASE = sys.argv[1].rstrip('/'); PRE = sys.argv[2]
PAGES = [('home', '/', 1280), ('unit', '/#u=%E5%8F%B0%E7%81%A3%E9%9B%BB%E5%8A%9B%E8%82%A1%E4%BB%BD%E6%9C%89%E9%99%90%E5%85%AC%E5%8F%B8', 1280),
         ('keyword', '/#k=%E6%B8%85%E6%BD%94', 1280), ('mobile', '/#u=%E5%9C%8B%E7%AB%8B%E8%87%BA%E7%81%A3%E5%A4%A7%E5%AD%B8', 390)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        errs = []
        for name, path, w in PAGES:
            pg = await b.new_page(viewport={'width': w, 'height': 900})
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(BASE + path, wait_until='networkidle', timeout=60000)
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{PRE}-{name}.png', full_page=True)
            print(name, (await pg.inner_text('#app'))[:200].replace('\n', ' | '))
            await pg.close()
        if len(sys.argv) > 3:  # 廠商頁＋靜態頁
            pg = await b.new_page(viewport={'width': 1280, 'height': 900}); await pg.goto(BASE + sys.argv[3], wait_until='networkidle'); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{PRE}-vendor.png', full_page=True); print('vendor', (await pg.inner_text('#app'))[:200].replace('\n', ' | '))
        print('JS errors:', errs)
        await b.close()
asyncio.run(main())
