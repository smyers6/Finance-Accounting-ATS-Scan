"""Exercise the draft stack on a touch viewport after npm run portable."""
import os
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH'),args=['--no-sandbox'])
 for motion in ['reduce','no-preference']:
  p=b.new_page(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True,reduced_motion=motion)
  p.goto(Path('resume-studio.html').resolve().as_uri())
  p.locator('.pile').scroll_into_view_if_needed()
  c=p.context.new_cdp_session(p)
  def swipe(dx,dy):
   r=p.locator('.pile').bounding_box()
   for i in range(12):
    c.send('Input.dispatchTouchEvent',dict(type='touchStart' if not i else 'touchMove' if i<11 else 'touchEnd',touchPoints=[dict(x=195+dx*i/10,y=r['y']+120+dy*i/10)] if i<11 else []))
   p.wait_for_timeout(400)
  swipe(-90,0)
  assert p.locator('[data-preview="2"]').get_attribute('aria-pressed')=='true'
  p.locator('[data-preview="2"]').press('End')
  p.wait_for_timeout(500)
  assert '$8,400' in ' '.join(p.locator('.excerpt mark').all_inner_texts())
  swipe(100,0)
  assert p.locator('[data-preview="3"]').get_attribute('aria-pressed')=='true'
  y=p.evaluate('scrollY')
  swipe(0,-100)
  assert p.evaluate('scrollY')>y
  print(motion,'PASS')
