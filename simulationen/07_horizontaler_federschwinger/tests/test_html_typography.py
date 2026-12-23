"""Focused retest of superscript notation and chart/legend containment after resize."""
import json,os,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent
res=[]
def check(name,ok,details=''):
    res.append(dict(name=name,passed=bool(ok),details=str(details)))
    print('OK' if ok else 'FAIL',name,details,flush=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/tmp/sim06-chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
    p=b.new_page(viewport={'width':1366,'height':768},offline=True)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto((root.parent/'simulation.html').as_uri())
    p.wait_for_timeout(200)
    p.screenshot(path=str(root/'HTML07_Start_1366x768.png'),full_page=True)
    for w,h in [(1920,1080),(1366,768),(1000,690),(390,844)]:
        p.set_viewport_size(dict(width=w,height=h));p.locator('#reset').click()
        for k,v in [('D1','30'),('D2','5'),('A','15')]:
            e=p.locator('#'+k+'-field');e.fill(v);e.press('Enter')
        p.locator('#law').check();p.locator('#theory').check()
        t=p.evaluate('info(p).T/2');e=p.locator('#t-field');e.fill(str(t));e.press('Enter')
        p.wait_for_timeout(250)
        ok=p.evaluate('''()=>{let inside=(e,c)=>{let b=e.getBoundingClientRect(),r=c.getBoundingClientRect();return b.left>=r.left-.5&&b.right<=r.right+.5&&b.top>=r.top-.5&&b.bottom<=r.bottom+.5};let stars=[...document.querySelectorAll('#readout sup,#theoryRead sup,#lawRead sup')];let legends=[...document.querySelectorAll('.plotPanel .legend,.plotPanel .lawtext')];let charts=[...document.querySelectorAll('svg')];return {stars:stars.length===4&&stars.every(x=>x.textContent==='*'&&getComputedStyle(x).verticalAlign!=='baseline'),italic:[...document.querySelectorAll('#readout i,#theoryRead i,#lawRead i')].every(x=>getComputedStyle(x).fontStyle==='italic'),noOverflow:legends.filter(x=>x.offsetHeight).every(e=>inside(e,e.closest('.panel')))&&charts.every(e=>inside(e,e.closest('.panel'))),footer:document.querySelector('footer').getBoundingClientRect().top>=Math.max(...[...document.querySelectorAll('.panel')].map(e=>e.getBoundingClientRect().bottom))-.5}}''')
        check(f'{w}x{h}: Hochstellungen, Kursivgrößen, Diagramme und Legenden innerhalb der Panels',all(ok.values()),ok)
        p.screenshot(path=str(root/f'HTML07_Layout_{w}x{h}.png'),full_page=True)
    p.set_viewport_size(dict(width=1366,height=768));p.locator('#reset').click()
    for k,v in [('m','0,26'),('D1','24'),('D2','5'),('A','15')]:
        e=p.locator('#'+k+'-field');e.fill(v);e.press('Enter')
    p.locator('#law').check();p.locator('#theory').check()
    T=p.evaluate('info(p).T')
    for i,t in enumerate([.48*T,1.48*T]):
        e=p.locator('#t-field');e.fill(str(round(t,3)));e.press('Enter');p.locator('#mark'+str(i+1)).click()
    p.wait_for_timeout(200);p.screenshot(path=str(root/'HTML07_Asymmetrisch_1366x768.png'),full_page=True)
    check('Asymmetrischer Versuch mit zwei Zeitmarken und Theorie',p.locator('[data-marker]').count()==2 and p.locator('[data-guide]').count()==3 and p.locator('#lawRead sup').count()==2 and p.locator('#theoryRead sup').count()==1)
    check('Keine unbehandelten JavaScript-Fehler',not errors,errors)
    b.close()
(root/'html-typography-results.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
print('FINAL',sum(a['passed'] for a in res),'/',len(res),flush=True)
assert all(a['passed'] for a in res)
