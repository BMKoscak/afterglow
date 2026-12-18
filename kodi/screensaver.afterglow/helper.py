"""Afterglow skin helper: RunScript(screensaver.afterglow,<command>)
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
