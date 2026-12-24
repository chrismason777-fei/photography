def navigate(page,name):
 if page.locator('body.studio-page').count() and not page.locator('body.studio-nav-open').count():
  page.frames[1].locator('#app-menu').click()
 page.get_by_role('button',name=name,exact=True).click()
 if name=='My Lighting Recipes':
  assert 'Height: cm' not in page.locator('#main').inner_text()
  assert 'Distance: m' not in page.locator('#main').inner_text()
  page.screenshot(path='/workspace/batch5-evidence/recipes-populated.png',full_page=True)
  page.get_by_role('button',name='Manage recipes in Studio',exact=True).click()
def drawer(frame):
 if not frame.locator('.secondary-drawer').get_attribute('open') is not None:
  frame.locator('.secondary-drawer > summary').click()
def group(frame,selector):
 drawer(frame)
 node=frame.locator(selector)
 if node.get_attribute('open') is None:node.locator('summary').first.click()
def mode(frame,name):frame.locator('button[data-mode='+name+']').click()
def layout(frame,name):frame.locator('#layout-choice').select_option(name)
