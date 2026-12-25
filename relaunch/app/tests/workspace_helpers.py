def navigate(page,name):
 if page.locator('body.nav-collapsed').count():page.locator('#nav-toggle').click()
 aliases={'Lighting Lab':'Learn','Virtual Studio':'Experiment','Shoot':'Shoot','My Lighting Recipes':'Recipes'}
 target='Studio' if name in aliases else 'Settings & Backup' if name in ['Backup','Settings & Backup'] else name
 button=page.locator('#nav').get_by_role('button',name=target,exact=True)
 if 'active' not in (button.get_attribute('class') or ''):button.click()
 page.locator('#nav button.active').filter(has_text=target).wait_for()
 if name in aliases:
  tab=page.locator('.studio-tabs:visible').get_by_role('button',name=aliases[name],exact=True)
  if tab.get_attribute('aria-pressed')!='true':tab.click()
  page.locator('.studio-tabs:visible button[aria-pressed=true]').filter(has_text=aliases[name]).wait_for()
  if name=='My Lighting Recipes':page.get_by_role('button',name='Manage recipes in Studio',exact=True).click()
def drawer(frame):
 if frame.locator('.secondary-drawer').get_attribute('open') is None:frame.locator('.secondary-drawer > summary').click()
def group(frame,selector):
 drawer(frame)
 node=frame.locator(selector)
 for parent in node.locator('xpath=ancestor::details').all():
  if parent.get_attribute('open') is None:parent.locator(':scope > summary').click()
 if node.get_attribute('open') is None:node.locator('summary').first.click()
def mode(frame,name):
 label={'learn':'Learn','experiment':'Experiment','shoot':'Shoot'}[name]
 frame.page.locator('.studio-tabs:visible').get_by_role('button',name=label,exact=True).click()
def layout(frame,name):frame.locator('#layout-choice').select_option(name)
