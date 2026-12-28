"""Browser integration. Launch backend and frontend first; pip install playwright."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[2]
url=os.environ.get('GHAR_DEMO_URL','http://127.0.0.1:5173')
with sync_playwright() as p:
    opts={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
    executable=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')
    if Path(executable).exists(): opts['executable_path']=executable
    browser=p.chromium.launch(**opts)
    page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
    failures=[]; page.on('pageerror',lambda e:failures.append(str(e)))
    page.goto(url,wait_until='networkidle');expect(page.get_by_text('Model connected',exact=True)).to_be_visible()
    page.get_by_role('button',name='Estimate price').click();expect(page.get_by_text('Check the highlighted fields')).to_be_visible()
    page.get_by_role('button',name='Load example').click();expect(page.locator('#carpet_area_sqft')).to_have_value('1200')
    page.screenshot(path=str(ROOT/'docs/ghar-home.png'),full_page=True)
    page.get_by_role('button',name='Estimate price').click();expect(page.get_by_role('heading',name='Scenario estimate')).to_be_visible()
    expect(page.get_by_text('Prediction received',exact=True)).to_be_visible();expect(page.locator('.result-price')).to_contain_text('₹')
    expect(page.get_by_text('Model trained on generated examples',exact=False)).to_be_visible()
    page.screenshot(path=str(ROOT/'docs/ghar-result.png'),full_page=True)
    page.get_by_role('button',name='Configure another scenario').click();expect(page.get_by_role('heading',name='Explore a property estimate.')).to_be_visible()
    phone=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    phone.goto(url,wait_until='networkidle');expect(phone.get_by_text('Model connected',exact=True)).to_be_visible()
    assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile horizontal overflow'
    assert not failures, failures
    print('PASS: desktop metadata, invalid-input feedback, example, real HTTP prediction, result warning, back navigation, mobile fit; no page errors.')
    browser.close()
