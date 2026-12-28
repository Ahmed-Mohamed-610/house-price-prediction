"""Browser integration. Launch backend and frontend first; pip install playwright."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright, expect
ROOT=Path(__file__).resolve().parents[2]
url=os.environ.get('GHAR_DEMO_URL','http://127.0.0.1:5173')
with sync_playwright() as p:
    opts={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
    executable=os.environ.get('CHROMIUM_PATH')
    if executable: opts['executable_path']=executable
    browser=p.chromium.launch(**opts)
    page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
    failures=[]; page.on('pageerror',lambda e:failures.append(str(e)))
    page.goto(url,wait_until='networkidle');expect(page.get_by_text('Model connected',exact=True)).to_be_visible()
    assert not page.locator('#facing option[value="North-West"]').count()
    page.get_by_role('button',name='Estimate price').click();expect(page.get_by_text('Check the highlighted fields')).to_be_visible()
    expect(page.locator('#carpet_area_sqft')).to_have_attribute('aria-invalid','true')
    assert page.locator('#error-carpet_area_sqft').is_visible()
    page.get_by_role('button',name='Load example').click();expect(page.locator('#carpet_area_sqft')).to_have_value('1200')
    page.locator('#floor_num').fill('200')
    page.get_by_role('button',name='Estimate price').click();expect(page.locator('#error-floor_num')).to_contain_text('whole number')
    page.locator('#floor_num').fill('4')
    page.screenshot(path=str(ROOT/'docs/ghar-home.png'),full_page=True)
    page.get_by_role('button',name='Estimate price').click();expect(page.get_by_role('heading',name='Scenario estimate')).to_be_visible()
    expect(page.get_by_text('Prediction received',exact=True)).to_be_visible();expect(page.locator('.result-price')).to_contain_text('₹')
    expect(page.get_by_text('Model trained on generated examples',exact=False)).to_be_visible()
    expect(page.get_by_text('Reference error: held-out test')).to_be_visible()
    expect(page.get_by_text('not an uncertainty interval',exact=False)).to_be_visible()
    page.screenshot(path=str(ROOT/'docs/ghar-result.png'),full_page=True)
    page.get_by_role('button',name='Configure another scenario').click();expect(page.get_by_role('heading',name='Explore a property estimate.')).to_be_visible();expect(page.locator('#carpet_area_sqft')).to_have_value('1200')
    phone=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    phone.goto(url,wait_until='networkidle');expect(phone.get_by_text('Model connected',exact=True)).to_be_visible()
    assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile horizontal overflow'
    phone.get_by_role('button',name='Load example').click()
    phone.screenshot(path=str(ROOT/'docs/ghar-mobile.png'),full_page=True)
    phone.get_by_role('button',name='Estimate price').click();expect(phone.locator('.result-price')).to_contain_text('₹')
    assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'Mobile result overflow'
    phone.screenshot(path=str(ROOT/'docs/ghar-mobile-result.png'),full_page=True)
    # Broken metadata must not present an enabled estimation form.
    broken=browser.new_page()
    broken.route('**/api/metadata',lambda r:r.fulfill(status=200,content_type='application/json',body='{}'))
    broken.goto(url,wait_until='networkidle');expect(broken.get_by_text('Backend offline')).to_be_visible()
    assert broken.get_by_role('button',name='Estimate price').count()==0
    # Model change during an open form must not show a result for a stale catalog.
    stale=browser.new_page()
    stale.route('**/api/predict',lambda r:r.fulfill(status=200,content_type='application/json',body='{"predicted_price":1000000,"currency":"INR","model_name":"Linear regression","data_source":"synthetic","warnings":[],"test_rows":1011,"test_mae_inr":4000000,"model_sha256":"'+'0'*64+'"}'))
    stale.goto(url,wait_until='networkidle')
    stale.get_by_role('button',name='Load example').click();stale.get_by_role('button',name='Estimate price').click()
    expect(stale.get_by_text('The active model changed',exact=False)).to_be_visible()
    assert stale.locator('.result-price').count()==0
    assert not failures, failures
    print('PASS: desktop/mobile metadata, trained range and category feedback, example, real HTTP prediction, model error context, draft retention, mobile inference/fit, malformed metadata and stale model rejection; no page errors.')
    browser.close()
