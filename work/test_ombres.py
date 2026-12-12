from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import io, base64, numpy as np
from follow import hold
from hover import pal
from ombres import recolour
root=Path('../etudes/ombres').resolve()
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=br.new_page(viewport={'width':1248,'height':2700})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    assert p.goto('http://127.0.0.1:3000/').status==200
    p.wait_for_function('last>0')
    p.keyboard.down('ArrowRight')
    p.wait_for_function("mode==='run'")
    p.keyboard.up('ArrowRight')
    assert p.goto('http://127.0.0.1:3000/ombres/').status==200
    p.wait_for_timeout(350)
    print(errors,p.evaluate('[studio.open,document.querySelectorAll(".tile").length]'))
    p.set_default_timeout(2500)
    p.evaluate("""()=>{clothTime.value=7;clothTime.dispatchEvent(new Event('input'));studio.classList.add('print')}""")
    assert p.locator('.tile').count()==6
    p.locator('#desk').screenshot(path=root/'Ombres.png')
    p.evaluate("studio.classList.remove('print')")
    assert p.locator('.tile:visible').count()==6
    p.locator('.tile').nth(1).click()
    p.click('#flipCloth')
    p.click('#nextCloth')
    p.click('#prevCloth')
    p.set_viewport_size({'width':1366,'height':768})
    for n in range(6):
        p.select_option('#rightCloth',str(n))
        p.click('#tryCloth')
        p.wait_for_function('last>0')
        assert p.evaluate("backCloth.innerText.endsWith('%02d')"%(28 if n==0 else n+33))
        data=p.evaluate('''()=>{
            const c=document.createElement('canvas')
            c.width=19*160;c.height=112
            const g=c.getContext('2d')
            meta.wall_rest.forEach((id,j)=>{
                pose=id
                for(const side of [-1,1]){dir=side;render()}
                g.drawImage(imgs.atlas,id%7*160,Math.floor(id/7)*112,160,112,j*160,0,160,112)
            })
            return c.toDataURL().split(',')[1]
        }''')
        seen=np.array(Image.open(io.BytesIO(base64.b64decode(data))).convert('RGBA'))
        for j in range(19):
            a=hold(min(j,7),max(0,j-7))
            expected=pal[recolour(a,n,[0,1,2,2,1,0,0,0][min(j,7)])]
            assert np.array_equal(seen[:,160*j:160*j+160],expected),(n,j)
        p.click('#backCloth')
    print(errors)
    assert not errors
    br.close()
