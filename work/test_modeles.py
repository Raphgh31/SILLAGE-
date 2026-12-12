from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import io, base64, numpy as np
from follow import hold
from modeles import pal
from modeles import study
root=Path('../etudes/modeles').resolve()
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
    assert p.goto('http://127.0.0.1:3000/modeles/').status==200
    p.wait_for_function('studio.open')
    print(errors,p.evaluate('[studio.open,document.querySelectorAll(".tile").length]'))
    p.set_default_timeout(2500)
    p.evaluate("""()=>{refSwitch.click();clothTime.value=7;clothTime.dispatchEvent(new Event('input'));studio.classList.add('print')}""")
    assert p.locator('.tile').count()==9
    p.locator('#desk').screenshot(path=root/'Modeles.png')
    p.evaluate("studio.classList.remove('print');refSwitch.click()")
    assert p.locator('.tile:visible').count()==9
    p.select_option('#loopCloth','clip')
    p.click('#stopCloth')
    for frame in [2,37,69,117]:
        p.locator('#clothTime').evaluate("(el,i)=>{el.value=i;el.dispatchEvent(new Event('input'))}",frame)
        p.locator('.tile').nth(3).screenshot(path=f'../../modeles{frame}.png')
    p.select_option('#loopCloth','contact')
    p.locator('.tile').nth(3).click()
    p.click('#flipCloth')
    p.click('#nextCloth')
    p.click('#prevCloth')
    p.set_viewport_size({'width':1366,'height':768})
    for n in range(9):
        p.select_option('#rightCloth',str(n))
        p.click('#tryCloth')
        p.wait_for_function('last>0')
        assert p.evaluate('backCloth.innerText').endswith(str(n+54) if n else 'V14')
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
            expected=pal[study(n,j)]
            assert np.array_equal(seen[:,160*j:160*j+160],expected),(n,j)
        p.click('#backCloth')
    print(errors)
    assert not errors
    br.close()
