from pathlib import Path
from playwright.sync_api import sync_playwright
import csv,json
ROOT=Path(__file__).resolve().parents[2]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':1000}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((ROOT/'docs/index.html').read_text()); assert page.locator('#content .card').count()==4
 page.select_option('#from','2024');page.select_option('#to','2016');assert 'intervalo válido' in page.locator('#overviewChart').inner_text();page.select_option('#to','2024');assert page.locator('#overviewChart svg').count()==1
 page.click('[data-page="1"]');page.select_option('#seasonMode','mean_index');assert 'Índice' in page.locator('#season').inner_text();page.screenshot(path=str(ROOT/'v2/f05/patterns.png'),full_page=True)
 page.click('[data-page="2"]');page.select_option('#threshold','25');assert '0/66' in page.locator('#riskResults').inner_text();page.select_option('#threshold','15');assert '6/66' in page.locator('#riskResults').inner_text()
 page.click('[data-page="3"]');page.select_option('#base','persistence');assert page.locator('#baseChart svg').count()==1
 page.click('[data-page="4"]');page.select_option('#metric','rmse_gwh');page.select_option('#alertMode','interval');assert '13' in page.locator('#mlResult').inner_text();page.select_option('#model','random_forest');assert page.locator('#alertMode').input_value()=='point';page.select_option('#model','ridge');page.screenshot(path=str(ROOT/'v2/f05/ml.png'),full_page=True)
 page.click('[data-page="5"]');assert page.locator('#econResult tbody tr').count()==9
 # Compare UI calculations with Python outputs using exact rows exposed by the page.
 expected={r['policy']:float(r['penalty_pen']) for r in csv.DictReader((ROOT/'v2/f04/economic_policies.csv').open())}
 with page.expect_download() as dl:page.click('#exportEcon')
 rows=list(csv.DictReader(open(dl.value.path())));assert len(rows)==9
 for r in rows: assert abs(float(r['penalty_pen'])-expected[r['policy']])<1e-5,(r,expected[r['policy']])
 page.fill('#ref','2600');assert page.locator('#econResult tbody tr').count()==9
 page.fill('#share','0');assert page.locator('#exportEcon').is_disabled();page.click('#reset');assert page.locator('#exportEcon').is_enabled();page.screenshot(path=str(ROOT/'v2/f05/economics.png'),full_page=True)
 page.click('[data-page="6"]');assert 'Trazabilidad' in page.locator('#content').inner_text();page.click('#restart');assert page.locator('#overviewChart svg').count()==1
 page.set_viewport_size({'width':390,'height':844});page.click('[data-page="1"]');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth');page.screenshot(path=str(ROOT/'v2/f05/mobile.png'),full_page=True)
 assert not errors,errors
 b.close();print('PASS: 7 chapters; filters, alert rules, economic parity (9 policies), CSV download, invalid values, reset, mobile width; no page errors.')
