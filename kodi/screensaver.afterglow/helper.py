"""Afterglow skin helper: RunScript(screensaver.afterglow,<command>)
  firstrun        switch on the Afterglow screensaver once, after the skin is installed
  screensaver     make Afterglow the active screensaver (offers to install it if missing)
  preview         start the screensaver now
  theme=<Name>    switch accent colour: Ember, Signal, Sodium, Mint, Rose
"""
import sys, json
import xbmc

ICON = 'special://home/addons/screensaver.afterglow/resources/icon.png'

def rpc(method, **params):
    return json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})))

def note(msg, ms=4000):
    xbmc.executebuiltin('Notification(Afterglow,%s,%d,%s)' % (msg, ms, ICON))

def use_screensaver():
    if not xbmc.getCondVisibility('System.HasAddon(screensaver.afterglow)'):
        return False
    rpc('Settings.SetSettingValue', setting='screensaver.mode', value='screensaver.afterglow')
    return True

cmd = sys.argv[1] if len(sys.argv) > 1 else ''
if cmd == 'firstrun':
    xbmc.executebuiltin('Skin.SetBool(firstrun_ss)')
    if use_screensaver():
        note('Late Show screensaver on', 5000)
elif cmd == 'screensaver':
    if use_screensaver():
        note('Afterglow screensaver selected')
    else:
        xbmc.executebuiltin('InstallAddon(screensaver.afterglow)')
elif cmd == 'preview':
    xbmc.executebuiltin('ActivateScreensaver')
elif cmd.startswith('theme='):
    name = cmd.split('=', 1)[1].strip()
    rpc('Settings.SetSettingValue', setting='lookandfeel.skincolors', value='SKINDEFAULT' if name in ('', 'Ember') else name)
