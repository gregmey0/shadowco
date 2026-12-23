"""PDF d'un guide à partir de guide.html : python3 guide/render.py [dossier guide] [nom du PDF] [titre du pied de page]"""
import asyncio, sys, pathlib
from playwright.async_api import async_playwright
G=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).parent).resolve();OUT=sys.argv[2];T=sys.argv[3]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path="/usr/bin/google-chrome");p=await b.new_page();await p.goto((G/"guide.html").as_uri());await p.wait_for_timeout(500)
        await p.pdf(path=OUT,format="A4",print_background=True,prefer_css_page_size=True,display_header_footer=True,header_template="<span></span>",tagged=True,outline=True,
            footer_template=f'<div style="font:8px sans-serif;color:#777;width:100%;padding:0 17mm;display:flex;justify-content:space-between"><span>{T}</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
        await b.close()
asyncio.run(main())
