# Afterglow 1.3 — sounds, intro + splash, genre icons, studio stamp, weather (exec'd by build_skin.py)
import re as _re13

GENRE_PACK = 'resource://resource.images.moviegenreicons.afterglow/'
WEATHER_PACK = 'resource://resource.images.weathericons.afterglow/'

# ------------------------------------------------------------------ helper script (lives in the screensaver add-on)
open(os.path.join(ROOT, '..', 'screensaver.afterglow', 'helper.py'), 'w').write('''"""Afterglow skin helper: RunScript(screensaver.afterglow,<command>)
  firstrun        one-time setup after install or update (screensaver, sounds, splash)
  screensaver     make Afterglow the active screensaver (offers to install it if missing)
  preview         start the screensaver now
  sounds=on|kodi|off   Late Show interface sounds, Kodi's defaults, or none
  splash=on|off   show or remove the Afterglow splash while Kodi loads
  visualiser=on|off|toggle  Afterglow shaders in Kodi's Shadertoy visualiser
  remote=on|off|toggle  install or remove the Afterglow remote keymap
  theme=<Name>    switch accent colour: Ember, Signal, Sodium, Mint, Rose
"""
import hashlib, json, os, shutil, sys
import xbmc, xbmcvfs

ICON = 'special://home/addons/screensaver.afterglow/resources/icon.png'
SPLASH_SRC = 'special://home/addons/screensaver.afterglow/resources/splash.jpg'
SPLASH_DST = 'special://home/media/splash.jpg'
SOUNDS = {'on': 'resource.uisounds.afterglow', 'kodi': 'resource.uisounds.kodi', 'off': ''}
KEYMAP = 'special://profile/keymaps/afterglow-remote.xml'
_SHORTCUTS = """
      <red>ActivateWindow(Videos,videodb://movies/titles/,return)</red>
      <green>ActivateWindow(Videos,videodb://tvshows/titles/,return)</green>
      <yellow>ActivateWindow(Music,musicdb://,return)</yellow>
      <blue>FullScreen</blue>
      <title>ContextMenu</title>
      <contentsmenu>ContextMenu</contentsmenu>
      <menu>ContextMenu</menu>
      <select mod="longpress">ContextMenu</select>"""
KEYMAP_XML = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Afterglow remote shortcuts. Installed and removed from Skin settings -> Remote. -->
<keymap>
  <global>
    <remote>%s
    </remote>
    <keyboard>
      <menu>ContextMenu</menu>
      <return mod="longpress">ContextMenu</return>
      <enter mod="longpress">ContextMenu</enter>
      <f1>ActivateWindow(Videos,videodb://movies/titles/,return)</f1>
      <f2>ActivateWindow(Videos,videodb://tvshows/titles/,return)</f2>
      <f3>ActivateWindow(Music,musicdb://,return)</f3>
      <f4>FullScreen</f4>
    </keyboard>
  </global>
  <FullscreenVideo>
    <remote><up>OSD</up><down>Info</down><select>OSD</select><title>ContextMenu</title><menu>OSD</menu></remote>
    <keyboard><up>OSD</up><down>Info</down></keyboard>
  </FullscreenVideo>
</keymap>
""" % _SHORTCUTS


def rpc(method, **params):
    return json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})))


def note(msg, ms=4000):
    xbmc.executebuiltin('Notification(Afterglow,%s,%d,%s)' % (msg, ms, ICON))


def has(cond):
    return xbmc.getCondVisibility(cond)


def use_screensaver():
    if not has('System.HasAddon(screensaver.afterglow)'):
        return False
    rpc('Settings.SetSettingValue', setting='screensaver.mode', value='screensaver.afterglow')
    return True


def use_sounds(which):
    addon = SOUNDS.get(which, '')
    if addon and not has('System.HasAddon(%s)' % addon):
        xbmc.executebuiltin('InstallAddon(%s)' % addon)
        return False
    rpc('Settings.SetSettingValue', setting='lookandfeel.soundskin', value=addon)
    return True


def use_remote(on, quiet=False):
    path = xbmcvfs.translatePath(KEYMAP)
    if on:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w') as f:
            f.write(KEYMAP_XML)
    elif os.path.exists(path):
        os.remove(path)
    xbmc.executebuiltin('Action(reloadkeymaps)')
    xbmc.executebuiltin('Skin.%s(remote_keys)' % ('SetBool' if on else 'Reset'))
    if not quiet:
        note('Remote shortcuts on' if on else 'Remote shortcuts off')


SHADERTOY = 'visualization.shadertoy'


def use_visualiser(on):
    """Afterglow visualiser = Kodi's Shadertoy visualiser running the Afterglow shaders."""
    if not on:
        rpc('Settings.SetSettingValue', setting='musicplayer.visualisation', value='')
        xbmc.executebuiltin('Skin.Reset(viz_on)')
        note('Visualiser off')
        return True
    # installed but disabled (common for system add-ons): switch it on
    rpc('Addons.SetAddonEnabled', addonid=SHADERTOY, enabled=True)
    if not has('System.HasAddon(%s)' % SHADERTOY):
        xbmc.executebuiltin('InstallAddon(%s)' % SHADERTOY, True)
        for _ in range(240):                                  # up to 2 minutes for the download
            if has('System.HasAddon(%s)' % SHADERTOY):
                break
            xbmc.sleep(500)
    if not has('System.HasAddon(%s)' % SHADERTOY):
        note('Shadertoy is not available here, so the visualiser stays off', 6000)
        return False
    import xbmcaddon
    presets = os.path.join(xbmcvfs.translatePath(xbmcaddon.Addon().getAddonInfo('path')), 'resources', 'visualiser', 'presets.json')
    toy = xbmcaddon.Addon(SHADERTOY)
    toy.setSetting('presetfile', presets)
    toy.setSetting('ownshader', 'false')
    rpc('Settings.SetSettingValue', setting='musicplayer.visualisation', value=SHADERTOY)
    xbmc.executebuiltin('Skin.SetBool(viz_on)')
    note('Visualiser on: Vinyl, Marquee and Projector')
    return True


def md5(path):
    with open(path, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()


def use_splash(on, quiet=False):
    src, dst = xbmcvfs.translatePath(SPLASH_SRC), xbmcvfs.translatePath(SPLASH_DST)
    ours = os.path.exists(dst) and os.path.exists(src) and md5(dst) == md5(src)
    if on:
        if os.path.exists(dst) and not ours:
            if not quiet:
                note('You already have your own splash, so it was kept')
            return False
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        if not quiet:
            note('Splash on: you will see it next time Kodi starts')
        return True
    if ours:
        os.remove(dst)
    if not quiet:
        note('Afterglow splash removed')
    return True


cmd = sys.argv[1] if len(sys.argv) > 1 else ''
if cmd == 'firstrun':
    done = []
    if not has('Skin.HasSetting(firstrun_ss)'):
        xbmc.executebuiltin('Skin.SetBool(firstrun_ss)')
        if use_screensaver():
            done.append('screensaver')
    if not has('Skin.HasSetting(firstrun_13)'):
        xbmc.executebuiltin('Skin.SetBool(firstrun_13)')
        if has('System.HasAddon(resource.uisounds.afterglow)') and use_sounds('on'):
            done.append('sounds')
        try:
            if use_splash(True, quiet=True):
                done.append('splash')
        except Exception as exc:
            xbmc.log('[afterglow] splash: %r' % exc, xbmc.LOGWARNING)
    if not has('Skin.HasSetting(firstrun_14)'):
        xbmc.executebuiltin('Skin.SetBool(firstrun_14)')
        try:
            use_remote(True, quiet=True); done.append('remote shortcuts')
        except Exception as exc:
            xbmc.log('[afterglow] keymap: %r' % exc, xbmc.LOGWARNING)
    if done:
        note('Late Show ' + ', '.join(done) + ' on', 5000)
elif cmd == 'screensaver':
    if use_screensaver():
        note('Afterglow screensaver selected')
    else:
        xbmc.executebuiltin('InstallAddon(screensaver.afterglow)')
elif cmd == 'preview':
    xbmc.executebuiltin('ActivateScreensaver')
elif cmd.startswith('sounds='):
    which = cmd.split('=', 1)[1]
    if use_sounds(which):
        note({'on': 'Late Show sounds on', 'kodi': "Kodi's default sounds", 'off': 'Interface sounds off'}.get(which, 'Sounds changed'))
elif cmd.startswith('remote='):
    arg = cmd.split('=', 1)[1]
    use_remote(not has('Skin.HasSetting(remote_keys)') if arg == 'toggle' else arg == 'on')
elif cmd.startswith('visualiser='):
    arg = cmd.split('=', 1)[1]
    use_visualiser(not has('Skin.HasSetting(viz_on)') if arg == 'toggle' else arg == 'on')
elif cmd.startswith('splash='):
    use_splash(cmd.split('=', 1)[1] == 'on')
elif cmd.startswith('theme='):
    name = cmd.split('=', 1)[1].strip()
    rpc('Settings.SetSettingValue', setting='lookandfeel.skincolors', value='SKINDEFAULT' if name in ('', 'Ember') else name)
''')

# ------------------------------------------------------------------ intro (Startup window)
def _bulb_row(y, n=19, x0=560, step=44, d0=200):
    return ''.join(img('common/bulb.png', l=x0 + k * step - 16, t=y - 16, w=32, h=32, color='bulb',
                       anim=f'<animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="160" delay="{d0 + k * 45}"/></animation>') for k in range(n))
_skip = ''.join(f'<{a}>CancelAlarm(ag_intro,true)</{a}><{a}>ReplaceWindow($INFO[System.StartupWindow])</{a}>' for a in ('onclick', 'onback', 'onleft', 'onright', 'onup', 'ondown'))
put('Startup.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<window>
<defaultcontrol always="true">1</defaultcontrol>
<backgroundcolor>FF0A0A0A</backgroundcolor>
<onload condition="Skin.HasSetting(nointro)">ReplaceWindow($INFO[System.StartupWindow])</onload>
<onload condition="!Skin.HasSetting(nointro)">AlarmClock(ag_intro,ReplaceWindow($INFO[System.StartupWindow]),00:03,silent)</onload>
<animation type="WindowClose"><effect type="fade" start="100" end="0" time="350"/></animation>
<controls>
{img('common/white.png', color='bg')}
<control type="group"><visible>!Skin.HasSetting(nointro)</visible>
 {_bulb_row(150)}{_bulb_row(930, d0=600)}
 <control type="group"><left>660</left><top>190</top><width>600</width><height>600</height>
  <animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="500"/><effect type="zoom" start="70" end="100" center="300,300" time="1100" tween="back" easing="out"/></animation>
  <control type="group"><animation effect="rotate" end="-360" center="300,300" time="1600" loop="true" condition="true">Conditional</animation>
   {img('osd/record.png', l=0, t=0, w=600, h=600)}
   {img('common/circle.png', l=180, t=180, w=240, h=240, color='accent')}
   {lbl('afterglow', l=180, t=228, w=240, h=40, font='f_bodyB', color='onfocus', align='center')}
   {lbl('Side A  ·  Late Show', l=180, t=330, w=240, h=30, font='f_tiny', color='onfocus', align='center')}
   {img('common/circle.png', l=292, t=292, w=16, h=16, color='bg')}
  </control>
 </control>
 <control type="group"><left>0</left><top>0</top>
  <animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="400" delay="1300"/></animation>
  {img('common/grad-up.png', l=0, t=640, w=1920, h=440, color='FF0A0A0A').replace('<texture', '<texture flipy="true"')}
  {img('home/logo-big.png', l=560, t=760, w=800, h=150, aspect='keep')}
  <control type="image"><left>560</left><top>760</top><width>800</width><height>150</height><texture colordiffuse="accent">home/logo-big-dot.png</texture><aspectratio>keep</aspectratio>
   <animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="200" delay="1900"/></animation></control>
 </control>
 {lbl('Late Show  ·  press any key to skip', l=0, t=1010, w=1920, h=30, font='f_tiny', color='dim', align='center')}
</control>
<control type="button" id="1"><left>-20</left><top>-20</top><width>1</width><height>1</height><label/><texturefocus/><texturenofocus/>{_skip}</control>
</controls>
</window>
''')

# ------------------------------------------------------------------ info page: genre chips + studio stamp

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skin_v13_info.py')).read())
