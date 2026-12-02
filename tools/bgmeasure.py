import asyncio,json,glob,os
from playwright.async_api import async_playwright
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pages=sorted(set(os.path.dirname(f) for f in glob.glob('*/index.html')+glob.glob('it/*/index.html')))+['','it']
pages=[p for p in pages if not p.startswith(('dist','golive','tools','assets'))]
JS="""()=>{const o=[];document.querySelectorAll('[data-id]').forEach(e=>{const cs=getComputedStyle(e);if(!cs.backgroundImage.includes('url('))return;const b=e.getBoundingClientRect();if(b.width<50||b.height<50)return;
const img=new Image();img.src=cs.backgroundImage.slice(5,-2);
const pe=e.closest("[data-elementor-id]");o.push({pid:pe?pe.dataset.elementorId:"",id:e.dataset.id,w:Math.round(b.width),h:Math.round(b.height),size:cs.backgroundSize,rep:cs.backgroundRepeat,pos:cs.backgroundPosition,att:cs.backgroundAttachment,src:img.src.split('/').pop(),nw:img.naturalWidth,nh:img.naturalHeight})});return o}"""
async def main():
    res={}
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in [390,820,1440]:
            pg=await b.new_page(viewport={'width':w,'height':900})
            for pth in pages:
                await pg.goto('http://localhost:8811/'+pth+('/' if pth else '')); await pg.wait_for_timeout(300)
                for x in await pg.evaluate(JS):
                    res.setdefault((pth,x['id']),{})[w]=x
            await pg.close()
        await b.close()
    json.dump({f'{k[0]}|{k[1]}':v for k,v in res.items()},open('/tmp/bgres.json','w'))
asyncio.run(main())
