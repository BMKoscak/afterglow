"""Afterglow · Late Show screensaver — Now Showing, Night Clock, Turntable.

Everything visual lives in resources/skins/default/1080i/screensaver-afterglow.xml;
this script only picks what to show and feeds it to the window as properties.
"""
import json
import random
import threading
import time

import xbmc
import xbmcaddon
import xbmcgui

ADDON = xbmcaddon.Addon()
PATH = ADDON.getAddonInfo('path')
STYLES = ['nowshowing', 'clock', 'turntable']
ACCENTS = {'SKINDEFAULT': 'FFFF6A3D', 'Signal': 'FF5B8CFF', 'Sodium': 'FFFFB23D', 'Mint': 'FF3DDC97', 'Rose': 'FFFF5A78'}


def rpc(method, **params):
    try:
        res = json.loads(xbmc.executeJSONRPC(json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})))
        return res.get('result') or {}
    except Exception:
        return {}


def setting_int(key, default):
    try:
        return ADDON.getSettingInt(key)
    except Exception:
        return default


def setting_bool(key, default):
    try:
        return ADDON.getSettingBool(key)
    except Exception:
        return default


def runtime(seconds):
    m = int(seconds or 0) // 60
    if not m:
        return ''
    return '%dh %02dm' % (m // 60, m % 60) if m >= 60 else '%dm' % m


def accent():
    skin = xbmc.getSkinDir()
    if skin != 'skin.afterglow':
        return 'FFFF6A3D'
    value = rpc('Settings.GetSettingValue', setting='lookandfeel.skincolors').get('value', 'SKINDEFAULT')
    return ACCENTS.get(value, 'FFFF6A3D')


def films():
    props = ['title', 'year', 'genre', 'rating', 'runtime', 'tagline', 'mpaa', 'art', 'plot']
    items = []
    for m in rpc('VideoLibrary.GetMovies', properties=props, sort={'method': 'random'}, limits={'end': 60}).get('movies', []):
        art = m.get('art', {})
        if art.get('fanart'):
            items.append({'kind': 'Feature presentation', 'title': m.get('title', ''), 'year': str(m.get('year') or ''),
                          'genre': ' / '.join(m.get('genre', [])[:2]), 'rating': ('%.1f' % m['rating']) if m.get('rating') else '',
                          'runtime': runtime(m.get('runtime')), 'line': m.get('tagline') or m.get('plot', ''), 'mpaa': m.get('mpaa', ''),
                          'fanart': art['fanart'], 'logo': art.get('clearlogo', '')})
    shows = rpc('VideoLibrary.GetTVShows', properties=['title', 'year', 'genre', 'rating', 'art', 'plot', 'season'],
                sort={'method': 'random'}, limits={'end': 30}).get('tvshows', [])
    for s in shows:
        art = s.get('art', {})
        if art.get('fanart'):
            seasons = s.get('season') or 0
            items.append({'kind': 'Series', 'title': s.get('title', ''), 'year': str(s.get('year') or ''),
                          'genre': ' / '.join(s.get('genre', [])[:2]), 'rating': ('%.1f' % s['rating']) if s.get('rating') else '',
                          'runtime': ('%d season%s' % (seasons, '' if seasons == 1 else 's')) if seasons else '', 'line': s.get('plot', ''),
                          'mpaa': '', 'fanart': art['fanart'], 'logo': art.get('clearlogo', '')})
    random.shuffle(items)
    return items


def albums():
    out = []
    for a in rpc('AudioLibrary.GetAlbums', properties=['title', 'artist', 'year', 'thumbnail', 'genre'],
                 sort={'method': 'random'}, limits={'end': 40}).get('albums', []):
        if a.get('thumbnail'):
            out.append({'title': a.get('title', ''), 'artist': ', '.join(a.get('artist', [])), 'year': str(a.get('year') or ''),
                        'genre': ' / '.join(a.get('genre', [])[:2]), 'cover': a['thumbnail']})
    return out


class Exit(xbmc.Monitor):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def onScreensaverDeactivated(self):
        self.callback()


class LateShow(xbmcgui.WindowXMLDialog):
    def onInit(self):
        self.stop = False
        self.monitor = Exit(self.exit)
        style = setting_int('style', 0)
        if style == 3:
            style = random.randint(0, 2)
        self.interval = max(6, setting_int('interval', 14))
        bright = max(20, min(100, setting_int('brightness', 70)))
        self.setProperty('accent', accent())
        self.setProperty('fg', '%02XF2F0EC' % int(255 * bright / 100))
        self.setProperty('fgdim', '%02XA6A29B' % int(255 * bright / 100 * 0.8))
        self.setProperty('clock', 'true' if setting_bool('clock', True) else '')
        self.setProperty('lights', 'true' if setting_bool('lights', True) else '')
        self.setProperty('screen', str(random.randint(1, 9)))

        self.items = []
        if STYLES[style] == 'nowshowing':
            self.items = films()
            if not self.items:
                style = 1
                self.setProperty('fallback', 'true')
        elif STYLES[style] == 'turntable':
            self.items = albums()
        self.style = STYLES[style]
        self.setProperty('style', self.style)
        threading.Thread(target=self.run, daemon=True).start()

    # ---------------------------------------------------------------
    def swap(self, apply):
        self.setProperty('swap', 'true')
        if self.wait(0.7):
            return True
        apply()
        self.clearProperty('swap')
        return False

    def wait(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            if self.stop or self.monitor.waitForAbort(0.25):
                return True
        return False

    def run(self):
        try:
            if self.style == 'nowshowing':
                self.loop_items(self.show_film)
            elif self.style == 'turntable':
                if self.items:
                    self.loop_items(self.show_album)
                else:
                    self.setProperty('shelfempty', 'true')
                    self.wait(10 ** 6)
            else:
                self.loop_clock()
        except Exception as exc:  # never leave a frozen screensaver behind
            xbmc.log('[screensaver.afterglow] %r' % exc, xbmc.LOGWARNING)

    def loop_items(self, show):
        i = 0
        show(self.items[0], first=True)
        while not self.wait(self.interval):
            i = (i + 1) % len(self.items)
            if self.swap(lambda: show(self.items[i])):
                return

    def show_film(self, it, first=False):
        for k in ('title', 'year', 'genre', 'rating', 'runtime', 'line', 'mpaa', 'fanart', 'logo', 'kind'):
            self.setProperty(k, it.get(k, ''))
        self.setProperty('screen', str(random.randint(1, 9)))

    def show_album(self, it, first=False):
        for k in ('title', 'artist', 'year', 'genre', 'cover'):
            self.setProperty('al_' + k, it.get(k, ''))

    def loop_clock(self):
        # wander around the screen so nothing burns in (1080p canvas, clock block is 1200x440)
        def move():
            try:
                self.getControl(300).setPosition(random.randint(40, 1920 - 1200 - 40), random.randint(40, 1080 - 440 - 40))
            except Exception:
                pass
        move()
        while not self.wait(45):
            if self.swap(move):
                return

    def onAction(self, action):
        self.exit()

    def exit(self):
        self.stop = True
        self.close()


if __name__ == '__main__':
    saver = LateShow('screensaver-afterglow.xml', PATH, 'default', '1080i')
    saver.doModal()
    del saver
