from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import io
root=Path('../etudes/capes').resolve()
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=br.new_page(viewport={'width':1248,'height':2700})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.goto('http://127.0.0.1:3000/')
    p.wait_for_timeout(350)
    print(errors,p.evaluate('[studio.open,document.querySelectorAll(".tile").length]'))
    p.set_default_timeout(2500)
    p.evaluate("""()=>{clothTime.value=7;clothTime.dispatchEvent(new Event('input'));studio.classList.add('print')}""")
    assert p.locator('.tile').count()==34
    p.locator('#desk').screenshot(path=root/'Raccords.png')
    p.evaluate("studio.classList.remove('print')")
    p.click('#archiveCloth')
    assert p.locator('.tile:visible').count()==28
    p.click('#archiveCloth')
    assert p.locator('.tile:visible').count()==6
    p.locator('.tile').nth(29).click()
    p.click('#flipCloth')
    p.click('#nextCloth')
    p.click('#prevCloth')
    p.set_viewport_size({'width':1366,'height':768})
    for n in range(34):
        p.select_option('#rightCloth',str(n))
        p.click('#tryCloth')
        p.wait_for_function('last>0')
        assert p.evaluate("backCloth.innerText.endsWith('%02d')"%n)
        p.evaluate('()=>{for(const id of meta.wall_rest){pose=id;render()}}')
        p.click('#backCloth')
    print(errors)
    assert not errors
    br.close()
