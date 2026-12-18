"""Depuis la racine, servir le dépôt sur 3011 et lancer python work/benchimpacts.py."""
from playwright.sync_api import sync_playwright
from statistics import median
import os

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'), args=['--no-sandbox'])
    print(browser.version)
    tabs = []
    for path in ('versions/v66','output'):
        p = browser.new_page(viewport={'width':960,'height':640})
        p.add_init_script('window.requestAnimationFrame=()=>0')
        p.goto('http://127.0.0.1:3011/'+path+'/?bastion')
        p.wait_for_function('Object.keys(imgs).length>3&&Object.values(imgs).every(i=>i.complete)',polling=50)
        p.evaluate("""()=>{
          window.bench=()=>{
            resetRoom();seed=0x51a6e;px=cam=ba.x-55;dir=1;baObserve(3)
            for(let i=0;i<120;i++){
             if(i===18||i===26)action('attack')
             if(typeof impactFrame==='function')impactFrame(1/60)
             else for(let j=0;j<4;j++)tick(1/240)
             render()
            }
            return ba.hp
          }
        }""")
        session=p.context.new_cdp_session(p)
        session.send('Performance.enable',{'timeDomain':'threadTicks'})
        tabs.append((p,session))
    def clock(session):
        return next(x['value'] for x in session.send('Performance.getMetrics')['metrics'] if x['name']=='ThreadTime')
    times=[[],[]]
    for i in [0,1,1,0,0,1,1,0]:
        p,session=tabs[i]
        p.bring_to_front()
        begin=clock(session)
        hp=p.evaluate('bench()')
        ms=(clock(session)-begin)*1000/120
        times[i].append(ms)
        print(i,round(ms,3),hp,flush=True)
    print('Médianes CPU en ms/image hors chauffe',*[round(median(t[1:]),3) for t in times])
    browser.close()
