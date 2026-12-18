# Afterglow 1.2 — settings, add-ons hub, playback ticket, helper script (exec'd by build_skin.py)

# spotlight kicker should say "Series" when the spotlight is showing TV
for _k, _v in enumerate(VARS):
    if _v.startswith('<variable name="HomeKicker">'):
        _i = _v.rindex('<value>')
        VARS[_k] = _v[:_i] + '<value condition="String.IsEqual(Container(5000).ListItem.DBType,tvshow)">Series$INFO[Container(5000).ListItem.Genre, · ]</value>' + _v[_i:]

# ------------------------------------------------------------------ helper script (themes, screensaver)
open(os.path.join(ROOT, '..', 'screensaver.afterglow', 'helper.py'), 'w').write('''"""Afterglow skin helper: RunScript(screensaver.afterglow,<command>)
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
''')

# ------------------------------------------------------------------ spotlight playlists
_PL = os.path.join(ROOT, 'playlists'); os.makedirs(_PL, exist_ok=True)
def _xsp(name, type_, rules, order, direction='descending', limit=12):
    r = ''.join(f'<rule field="{f}" operator="{o}"><value>{v}</value></rule>' for f, o, v in rules)
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>\n<smartplaylist type="{type_}"><name>{name}</name><match>all</match>{r}<limit>{limit}</limit><order direction="{direction}">{order}</order></smartplaylist>\n'
for _f, _body in {
    'spotlight_recent.xsp': _xsp('Spotlight · recent', 'movies', [], 'dateadded'),
    'spotlight_toprated.xsp': _xsp('Spotlight · acclaimed', 'movies', [('rating', 'greaterthan', '7')], 'random'),
    'spotlight_unwatched.xsp': _xsp('Spotlight · unwatched', 'movies', [('playcount', 'is', '0')], 'random'),
    'spotlight_progress.xsp': _xsp('Spotlight · in progress', 'movies', [('inprogress', 'true', '')], 'lastplayed'),
    'spotlight_shows.xsp': _xsp('Spotlight · shows', 'tvshows', [], 'random'),
}.items():
    open(os.path.join(_PL, _f), 'w').write(_body)

# ------------------------------------------------------------------ Skin Settings
TH_SW = [('Ember', 'FFFF6A3D', 'SKINDEFAULT'), ('Signal', 'FF5B8CFF', 'Signal'), ('Sodium', 'FFFFB23D', 'Sodium'), ('Mint', 'FF3DDC97', 'Mint'), ('Rose', 'FFFF5A78', 'Rose')]
def _theme_on(name, val):
    if name == 'Ember':
        return '[' + ' + '.join(f'!String.IsEqual(Skin.CurrentColourTheme,{v})' for _, _, v in TH_SW[1:]) + ']'
    return f'String.IsEqual(Skin.CurrentColourTheme,{val})'

def head(text):
    return f'<control type="label"><width>1100</width><height>64</height><font>f_tag</font><textcolor>accent</textcolor><aligny>center</aligny><label>{text}</label></control>'
def radio(cid, label, sel, oc, vis=None):
    v = f'<visible>{vis}</visible>' if vis else ''
    return f'<control type="radiobutton" id="{cid}"><width>1100</width><height>76</height><label>{label}</label><selected>{sel}</selected><onclick>{oc}</onclick><onleft>9000</onleft>{v}</control>'
def sbtn(cid, label, oc, label2='', vis=None):
    v = f'<visible>{vis}</visible>' if vis else ''
    l2 = f'<label2>{label2}</label2><textoffsetx>30</textoffsetx>' if label2 else ''
    return f'<control type="button" id="{cid}"><width>1100</width><height>76</height><label>{label}</label>{l2}<onclick>{oc}</onclick><onleft>9000</onleft>{v}</control>'
def toggle(cid, label, setting, invert=False):
    return radio(cid, label, ('!' if invert else '') + f'Skin.HasSetting({setting})', f'Skin.ToggleSetting({setting})')

def swatches():
    out = []
    for k, (name, hexv, val) in enumerate(TH_SW):
        x, cid = k * 220, 9210 + k
        on = _theme_on(name, val)
        out.append(f'<control type="button" id="{cid}"><left>{x}</left><top>0</top><width>208</width><height>76</height><label>{name}</label><font>f_smallM</font><textoffsetx>54</textoffsetx>'
                   f'<texturefocus border="16" colordiffuse="{hexv}">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass">common/rr16.png</texturenofocus>'
                   f'<focusedcolor>onfocus</focusedcolor><onleft>{cid - 1 if k else 9000}</onleft>' + (f'<onright>{cid + 1}</onright>' if k < len(TH_SW) - 1 else '')
                   + f'<onclick>RunScript({HELPER},theme={name})</onclick></control>')
        out.append(img('common/circle.png', l=x + 20, t=26, w=24, h=24, color=hexv, vis=f'!Control.HasFocus({cid})'))
        out.append(img('common/circle.png', l=x + 20, t=26, w=24, h=24, color='onfocus', vis=f'Control.HasFocus({cid})'))
        out.append(img('icons/check.png', l=x + 166, t=26, w=24, h=24, color='text', vis=f'{on} + !Control.HasFocus({cid})'))
        out.append(img('icons/check.png', l=x + 166, t=26, w=24, h=24, color='onfocus', vis=f'{on} + Control.HasFocus({cid})'))
    return f'<control type="group" id="9209"><width>1100</width><height>76</height><defaultcontrol>9210</defaultcontrol>{"".join(out)}</control>'

ROW_NAMES = {i: t for i, (t, *_r) in HOME_LISTS.items()}
CATS = [  # id, label, blurb, icon, controls
    ('home', 'Home', 'Choose what the menu shows, what the spotlight features and which rows appear.', 'home', 9101,
     head('Menu') + radio(9119, '● Playing (while something plays)', '!Skin.HasSetting(hidemenu_nowplaying)', 'Skin.ToggleSetting(hidemenu_nowplaying)')
     + ''.join(radio(9120 + k, lab, f'!Skin.HasSetting(hidemenu_{hid})', f'Skin.ToggleSetting(hidemenu_{hid})') for k, (lab, _oc, hid) in enumerate(MENU))
     + head('Spotlight') + sbtn(9130, 'Spotlight features', 'Skin.SelectBool(Spotlight features,' + ','.join(f'{l}|{b or "spot_random"}' for b, l, _ in SPOT_SOURCES) + ')', '$VAR[SpotlightName]')
     + head('Rows on Home') + ''.join(radio(9140 + k, ROW_NAMES[i], f'!Skin.HasSetting(hiderow_{i})', f'Skin.ToggleSetting(hiderow_{i})') for k, i in enumerate(HOME_LISTS))),
    ('look', 'Look &amp; feel', 'Accent colour, how artwork is framed, film grain, motion and your greeting.', 'eye', 9102,
     head('Accent colour') + swatches()
     + head('Picture') + toggle(9160, 'Full-bleed artwork (instead of the framed panel)', 'fullbleed')
     + toggle(9161, 'Film grain', 'nograin', invert=True) + toggle(9162, 'Motion — drifting art, spinning records, marquee lights', 'nomotion', invert=True)
     + head('Greeting') + toggle(9163, 'Time-of-day greeting above the spotlight', 'nogreeting', invert=True)
     + sbtn(9164, 'Your name', 'Skin.SetString(greetname)', '$INFO[Skin.String(greetname)]')),
    ('screensaver', 'Screensaver', 'The Late Show screensaver: Now Showing marquee, Night Clock or Turntable.', 'clock', 9103,
     head('Late Show screensaver')
     + sbtn(9170, 'Use the Afterglow screensaver', f'RunScript({HELPER},screensaver)', vis='System.HasAddon(screensaver.afterglow)')
     + sbtn(9171, 'Style, timing and clock…', 'Addon.OpenSettings(screensaver.afterglow)', vis='System.HasAddon(screensaver.afterglow)')
     + sbtn(9172, 'Preview it now', 'ActivateScreensaver', vis='System.HasAddon(screensaver.afterglow)')
     + sbtn(9173, 'Install the Afterglow screensaver', 'InstallAddon(screensaver.afterglow)', vis='!System.HasAddon(screensaver.afterglow)')
     + sbtn(9174, 'When it starts (Kodi interface settings)…', 'ActivateWindow(InterfaceSettings)')),
    ('playback', 'Playback', 'What appears on screen while you watch and listen.', 'play', 9104,
     head('Video') + toggle(9180, 'Now Showing ticket when a film starts', 'noticket', invert=True)
     + toggle(9181, 'Up Next card near the end of an episode', 'noupnext', invert=True)
     + toggle(9182, "\"You're watching\" screen when paused", 'nopausescreen', invert=True)
     + head('Music')
     + radio(9184, 'Afterglow visualiser: Vinyl, Marquee, Projector', 'Skin.HasSetting(viz_on)', f'RunScript({HELPER},visualiser=toggle)')
     + toggle(9185, 'Open music in the full-screen visualiser', 'vizfull')
     + toggle(9183, 'Hide the visualiser behind Now Playing', 'hideviz')),
    ('sound', 'Sound &amp; intro', 'Late Show interface sounds, the intro when Kodi starts, info pages and weather.', 'audio', 9106,
     head('Interface sounds')
     + sbtn(9300, 'Late Show sounds — projector and vinyl', f'RunScript({HELPER},sounds=on)', vis='System.HasAddon(resource.uisounds.afterglow)')
     + sbtn(9301, "Kodi's default sounds", f'RunScript({HELPER},sounds=kodi)')
     + sbtn(9302, 'No interface sounds', f'RunScript({HELPER},sounds=off)')
     + sbtn(9303, 'Sound volume and when to play (Kodi audio settings)…', 'ActivateWindow(SystemSettings)')
     + head('Intro') + toggle(9310, 'Animated intro when Kodi starts', 'nointro', invert=True)
     + sbtn(9311, 'Show the Afterglow splash while Kodi loads', f'RunScript({HELPER},splash=on)')
     + sbtn(9312, 'Remove the Afterglow splash', f'RunScript({HELPER},splash=off)')
     + head('Info pages') + toggle(9320, 'Genre icons', 'nogenreicons', invert=True) + toggle(9321, 'Studio stamp', 'nostudiostamp', invert=True)
     + head('Weather') + toggle(9330, 'Weather in the top bar', 'noweather', invert=True)
     + sbtn(9331, 'Choose a weather provider (Kodi service settings)…', 'ActivateWindow(ServiceSettings)')),
    ('remote', 'Remote', 'Shortcuts for TV remotes (HDMI-CEC), small remotes, keyboards and phone apps.', 'grid', 9107,
     head('Shortcuts')
     + radio(9400, 'Remote shortcuts (installs a small keymap)', 'Skin.HasSetting(remote_keys)',
             f'RunScript({HELPER},remote=toggle)')
     + head('What the buttons do')
     + tbox('[COLOR accent]Hold OK[/COLOR] or [COLOR accent]Menu / Options[/COLOR] — options for what is selected[CR]'
            '[COLOR FFFF5A5A]Red[/COLOR] Movies   [COLOR FF3DDC97]Green[/COLOR] TV shows   [COLOR FFFFD23D]Yellow[/COLOR] Music   [COLOR FF5B8CFF]Blue[/COLOR] back to what is playing[CR]'
            '[COLOR accent]While watching[/COLOR] — up: player controls · down: info · OK: player controls · [COLOR accent]music[/COLOR]: up/down skip tracks[CR]'
            '[COLOR accent]Anywhere[/COLOR] — Back closes menus and steps out · Left opens Options in Movies, TV shows and Music[CR]'
            '[COLOR accent]Keyboard[/COLOR] — F1 Movies · F2 TV shows · F3 Music · F4 back to what is playing[CR]'
            '[COLOR accent]Phone (Kore, Yatse)[/COLOR] — works as is; use their OSD and Context buttons', 0, 0, 1100, 300, font='f_body', color='FFCFCBC4')),
    ('about', 'About', 'Late Show · by Benjamin Koščak', 'info', 9105,
     head('Afterglow')
     + tbox('A quiet, cinematic skin and the Kodi companion to the Afterglow desktop app. Installed from the Afterglow repository, it updates itself and brings the Late Show screensaver along.[CR][CR]Free and open source (GPL-3.0) · github.com/BMKoscak/afterglow', 0, 0, 1100, 250, font='f_body', idattr='', extra='')
     + sbtn(9190, 'Check for updates', 'UpdateAddonRepos')
     + sbtn(9192, 'Reset all skin settings', 'Skin.ResetSettings')),
]

import re as _re12
SWATCH_IDS = {str(9210 + k) for k in range(5)}
def _wire(body):
    """Grouplists hand up/down to the next item, and a heading label there dead-ends the keys.
    Link every focusable control to its neighbours explicitly, skipping headings and hidden ones."""
    units = []
    for m in _re12.finditer(r'<control type="(?:radiobutton|button)" id="(\d+)">', body):
        cid = m.group(1)
        uid = '9209' if cid in SWATCH_IDS else cid
        if not units or units[-1] != uid:
            units.append(uid)
    def links(tag, cands):
        out = ''
        for j, c in enumerate(cands[:4]):
            cond = ' + '.join([f'Control.IsVisible({c})'] + [f'!Control.IsVisible({p})' for p in cands[:j]])
            out += f'<{tag} condition="{cond}">{c}</{tag}>'
        return out
    def nav_for(uid):
        i = units.index(uid)
        return links('ondown', units[i + 1:]) + links('onup', list(reversed(units[:i])))
    def add(m):
        cid = m.group(1); uid = '9209' if cid in SWATCH_IDS else cid
        return m.group(0) + nav_for(uid)
    body = _re12.sub(r'<control type="(?:radiobutton|button)" id="(\d+)">', add, body)
    # wrap each top-level control in its own group: the grouplist rewrites its direct children's
    # up/down, so the explicit links only survive one level down (like the swatches in 9209)
    def wrap(m):
        ctl, cid = m.group(0), m.group(1)
        if cid in SWATCH_IDS:
            return ctl
        vis = _re12.search(r'<visible>(.*?)</visible>', ctl)
        v = f'<visible>{vis.group(1)}</visible>' if vis else ''
        return f'<control type="group"><width>1100</width><height>76</height>{v}{ctl}</control>'
    return _re12.sub(r'<control type="(?:radiobutton|button)" id="(\d+)">.*?</control>', wrap, body)
CATS = [(c, l, b, ic, g, _wire(body)) for c, l, b, ic, g, body in CATS]

_catitems = ''.join(f'<item><label>{l}</label><label2>{b}</label2><icon>icons/{ic}.png</icon><property name="cat">{c}</property><onclick>SetFocus({g})</onclick></item>' for c, l, b, ic, g, _ in CATS)
_catright = ''.join(f'<onright condition="String.IsEqual(Container(9000).ListItem.Property(cat),{c})">{g}</onright>' for c, _l, _b, _ic, g, _ in CATS)
_groups = ''.join(f'''<control type="grouplist" id="{g}"><left>640</left><top>360</top><width>1180</width><height>690</height><itemgap>10</itemgap><onleft>9000</onleft><onright>{g + 50}</onright><pagecontrol>{g + 50}</pagecontrol>
 <visible>String.IsEqual(Container(9000).ListItem.Property(cat),{c})</visible><animation effect="fade" time="250">VisibleChange</animation>
 {body}</control>
<control type="scrollbar" id="{g + 50}"><left>1836</left><top>360</top><width>8</width><height>690</height><onleft>{g}</onleft><showonepage>false</showonepage>
 <visible>String.IsEqual(Container(9000).ListItem.Property(cat),{c})</visible></control>''' for c, _l, _b, _ic, g, body in CATS)

put('SkinSettings.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="Afterglow"/><param name="sub" value="Skin settings  ·  v$INFO[System.AddonVersion(skin.afterglow)]"/></include>
<control type="list" id="9000"><left>80</left><top>190</top><width>460</width><height>760</height>{_catright}{RISE(100)}
 <itemlayout width="460" height="96">{img('$INFO[ListItem.Icon]', l=36, t=30, w=36, h=36, color='muted')}{lbl('$INFO[ListItem.Label]', l=96, t=0, w=340, h=96, font='f_title', color='muted')}</itemlayout>
 <focusedlayout width="460" height="96">
  <control type="image"><left>0</left><top>6</top><width>460</width><height>84</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus(9000)</visible></control>
  <control type="image"><left>0</left><top>6</top><width>460</width><height>84</height><texture border="16" colordiffuse="glass">common/rr16.png</texture><visible>!Control.HasFocus(9000)</visible></control>
  {img('$INFO[ListItem.Icon]', l=36, t=30, w=36, h=36, color='onfocus', vis='Control.HasFocus(9000)')}{lbl('$INFO[ListItem.Label]', l=96, t=0, w=340, h=96, font='f_title', color='onfocus', vis='Control.HasFocus(9000)')}
  {img('$INFO[ListItem.Icon]', l=36, t=30, w=36, h=36, color='text', vis='!Control.HasFocus(9000)')}{lbl('$INFO[ListItem.Label]', l=96, t=0, w=340, h=96, font='f_title', color='text', vis='!Control.HasFocus(9000)')}
 </focusedlayout>
 <content>{_catitems}</content>
</control>
{img('common/white.png', l=590, t=200, w=2, h=820, color='line')}
<control type="group"><left>640</left><top>186</top>{RISE(200)}
 {lbl('$INFO[Container(9000).ListItem.Label]', l=-4, t=0, w=1180, h=96, font='f_h1s', color='white')}
 {tbox('$INFO[Container(9000).ListItem.Label2]', 0, 98, 1100, 80, font='f_body', color='muted')}
</control>
{_groups}
''', extra='<defaultcontrol always="true">9000</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

# ------------------------------------------------------------------ Add-ons hub (Home → Add-ons)
HUB_ROWS = [  # id, title, path, target
    (5901, 'Video add-ons', 'addons://sources/video/', 'videos'),
    (5902, 'Music add-ons', 'addons://sources/audio/', 'music'),
    (5903, 'Programs', 'addons://sources/executable/', 'programs'),
    (5904, 'Pictures', 'addons://sources/image/', 'pictures'),
    (5905, 'Games', 'addons://sources/game/', 'games'),
]
def _hubvar(name, info):
    vals = ''.join(f'<value condition="Control.HasFocus({i})">$INFO[Container({i}).ListItem.{info}]</value>' for i, *_ in HUB_ROWS)
    EXPS['Has' + name] = ' | '.join(f'[Control.HasFocus({i}) + !String.IsEmpty(Container({i}).ListItem.{info})]' for i, *_ in HUB_ROWS)
    return f'<variable name="{name}">{vals}</variable>'
VARS.append(_hubvar('HubFanart', 'Art(fanart)'))
VARS.append(_hubvar('HubName', 'Label'))
VARS.append(_hubvar('HubSummary', 'AddonSummary'))
VARS.append(_hubvar('HubCreator', 'AddonCreator'))
VARS.append(_hubvar('HubVersion', 'AddonVersion'))
VARS.append('<variable name="HubKind">' + ''.join(f'<value condition="Control.HasFocus({i})">{t}</value>' for i, t, *_ in HUB_ROWS) + '<value>Your add-ons</value></variable>')
EXPS['HubEmpty'] = ' + '.join(f'!Integer.IsGreater(Container({i}).NumItems,0)' for i, *_ in HUB_ROWS)
EXPS['HubRowFocus'] = ' | '.join(f'Control.HasFocus({i})' for i, *_ in HUB_ROWS)

_HUB_ORDER = [r[0] for r in HUB_ROWS]
def _hubrow(i, title, path, target):
    vis = f'Integer.IsGreater(Container({i}).NumItems,0) | Container({i}).IsUpdating'
    nav = row_nav(i, _HUB_ORDER, '9000')
    return f'''<control type="group"><width>1920</width><height>{66 + 220 + 68 + 80}</height><visible>{vis}</visible>
<control type="label"><left>96</left><top>0</top><width>1700</width><height>66</height><font>f_row</font><textcolor>text</textcolor><aligny>center</aligny><label>{title}$INFO[Container({i}).NumItems,  ·  ,]</label></control>
<control type="list" id="{i}"><left>82</left><top>66</top><width>1838</width><height>{220 + 68 + 80}</height><orientation>horizontal</orientation>
 <onback>SetFocus(9000)</onback>{nav}<visible>{vis}</visible>
 {square_layout(i, w=220)}
 <content target="{target}">{path}</content>
</control></control>'''
HUB_ACTIONS = [  # id, label, icon, onclick
    (9001, 'Get more add-ons', 'plus', 'ActivateWindow(AddonBrowser,addons://repos/,return)'),
    (9002, 'Search', 'search', 'ActivateWindow(AddonBrowser,addons://search/,return)'),
    (9003, 'Updates$INFO[System.AddonUpdateCount, (,)]', 'update', 'ActivateWindow(AddonBrowser,addons://outdated/,return)'),
    (9004, 'Install from zip', 'folder', 'InstallFromZip'),
    (9005, 'Manage all', 'settings', 'ActivateWindow(AddonBrowser,addons://user/,return)'),
]
_hubbtns = ''.join(f'''<control type="button" id="{cid}"><width>auto</width><height>64</height><label>{lab}</label><font>f_smallM</font><textoffsetx>28</textoffsetx>
<texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass">common/rr16.png</texturenofocus><onclick>{oc}</onclick></control>''' for cid, lab, _ic, oc in HUB_ACTIONS)

put('Custom_1120_AddonHub.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<window id="1120">
<defaultcontrol always="true">9000</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>
{anim_fade()}
<controls>
<include content="Backdrop"><param name="art" value="$VAR[HubFanart]"/><param name="ph" value="270"/><param name="show" value="$EXP[HasHubFanart]"/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[24001]"/><param name="sub" value="Everything you have installed"/></include>
<!-- focused add-on -->
<control type="group"><left>96</left><top>150</top><visible>$EXP[HubRowFocus]</visible><animation effect="fade" time="300">VisibleChange</animation>
 {img('common/circle.png', l=0, t=13, w=11, h=11, color='accent')}
 {lbl('$VAR[HubKind]', l=24, t=0, w=900, h=36, font='f_tag', color='muted')}
 {lbl('$VAR[HubName]', l=-4, t=36, w=630, h=90, font='f_h1s', color='white')}
 {lbl('$VAR[HubCreator]$VAR[HubVersion]', l=0, t=124, w=630, h=36, font='f_mono', color='dim')}
 {tbox('$VAR[HubSummary]', 0, 166, 620, 80, font='f_body', color='FFCFCBC4')}
</control>
<!-- nothing installed yet -->
<control type="group"><left>96</left><top>170</top><visible>$EXP[HubEmpty]</visible>{RISE(200)}
 {lbl('Add-ons', l=0, t=0, w=900, h=36, font='f_tag', color='accent')}
 {lbl('No add-ons yet.', l=-4, t=40, w=1200, h=100, font='f_h1', color='white')}
 {lbl('Streaming services, radio, weather, subtitles and more live in repositories. Get some from the official Kodi repository.', l=0, t=148, w=1200, h=40, font='f_body', color='muted')}
</control>
<control type="grouplist" id="9000"><left>96</left><top>400</top><width>1728</width><height>64</height><orientation>horizontal</orientation><itemgap>12</itemgap><ondown>5900</ondown>{RISE(250)}
 {_hubbtns}
</control>
<control type="grouplist" id="5900"><left>0</left><top>480</top><width>1920</width><height>600</height><orientation>vertical</orientation><itemgap>4</itemgap><usecontrolcoords>true</usecontrolcoords><onup>9000</onup>
 <animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="600" delay="300"/><effect type="slide" start="0,120" end="0,0" time="800" delay="250" tween="cubic" easing="out"/></animation>
 {''.join(_hubrow(*r) for r in HUB_ROWS)}
</control>
<include>Clock</include>
</controls>
</window>
''')
EXPS['HasHubFanart'] = EXPS['HasHubFanart']  # (defined by _hubvar)
# creator/version separators: "Team Kodi  ·  v1.2.3"
for _k, _v in enumerate(VARS):
    if _v.startswith('<variable name="HubVersion">'):
        VARS[_k] = _v.replace('.ListItem.AddonVersion]', '.ListItem.AddonVersion,  ·  v,]')

# ------------------------------------------------------------------ playback: Now Showing ticket + toggles
_vfs = FILES['VideoFullScreen.xml']
_vfs = _vfs.replace('<visible>Player.Paused + !Player.Seeking + !Window.IsVisible(videoosd) + !Window.IsVisible(fullscreeninfo)</visible>',
                    '<visible>Player.Paused + !Player.Seeking + !Window.IsVisible(videoosd) + !Window.IsVisible(fullscreeninfo) + !Skin.HasSetting(nopausescreen)</visible>')
_vfs = _vfs.replace('+ Integer.IsGreater(Player.Progress,95) + !Window.IsVisible(videoosd) + !Player.Paused</visible>',
                    '+ Integer.IsGreater(Player.Progress,95) + !Window.IsVisible(videoosd) + !Player.Paused + !Skin.HasSetting(noupnext)</visible>')
TICKET = f'''<!-- Now Showing ticket: slides in for a few seconds when a film starts -->
<control type="group"><left>80</left><top>70</top><width>780</width><height>212</height>
 <visible>String.IsEqual(Window(Home).Property(ag_ticket),1) + String.StartsWith(Player.Time(hh:mm:ss),00:0) + !Window.IsVisible(videoosd) + !Window.IsVisible(fullscreeninfo) + !Player.Paused</visible>
 <animation type="Visible"><effect type="fade" start="0" end="100" time="400" delay="900"/><effect type="slide" start="-900,0" end="0,0" time="900" delay="900" tween="back" easing="out"/><effect type="rotate" start="6" end="-2" center="390,106" time="900" delay="900" tween="cubic" easing="out"/></animation>
 <animation type="Hidden"><effect type="fade" start="100" end="0" time="500"/><effect type="slide" start="0,0" end="0,-120" time="600" tween="cubic" easing="in"/></animation>
 <animation effect="rotate" start="-2" end="-2" center="390,106" time="0" condition="true">Conditional</animation>
 <control type="image"><left>-40</left><top>-20</top><width>860</width><height>272</height><texture border="70" colordiffuse="AA000000">frames/shadow.png</texture></control>
 <control type="image"><left>0</left><top>0</top><width>780</width><height>212</height><texture colordiffuse="accent">common/ticket-wide.png</texture></control>
 {lbl('Now showing', l=40, t=22, w=540, h=30, font='f_tag', color='onfocus')}
 {lbl('$VAR[VideoTitle]', l=36, t=56, w=550, h=64, font='f_ticket', color='onfocus')}
 {lbl('$VAR[VideoSub]$INFO[VideoPlayer.VideoResolution,  ·  ,p]', l=40, t=118, w=540, h=36, font='f_smallM', color='onfocus')}
 {lbl('Screen 1  ·  Row G  ·  Seat 12', l=40, t=160, w=540, h=30, font='f_tiny', color='onfocus')}
 {lbl('Admit', l=600, t=40, w=180, h=40, font='f_tag', color='onfocus', align='center')}
 {lbl('One', l=600, t=74, w=180, h=60, font='f_h2', color='onfocus', align='center')}
 {lbl('$INFO[System.Time]', l=600, t=146, w=180, h=36, font='f_mono', color='onfocus', align='center')}
</control>
'''
_vfs = _vfs.replace('<!-- up next -->', TICKET + '<!-- up next -->')
_vfs = _vfs.replace('<controls>', '<onload>CancelAlarm(ag_ticket,true)</onload>'
                    '<onload condition="!Skin.HasSetting(noticket)">SetProperty(ag_ticket,1,home)</onload>'
                    '<onload>AlarmClock(ag_ticket,ClearProperty(ag_ticket,home),00:09,silent)</onload>\n<controls>', 1)
FILES['VideoFullScreen.xml'] = _vfs

# Kodi doesn't reliably draw VideoFullScreen's own controls over the video layer, so the
# pause screen, Up Next card and Now Showing ticket live in an auto-visible overlay dialog.
_vfs = FILES['VideoFullScreen.xml']
_a = _vfs.index('<controls>') + len('<controls>'); _b = _vfs.rindex('</controls>')
_overlay = _vfs[_a:_b]
FILES['VideoFullScreen.xml'] = _vfs[:_a] + '\n' + _vfs[_b:]
put('Custom_1121_PlayerOverlay.xml', f'''<?xml version="1.0" encoding="UTF-8"?>
<window type="dialog" id="1121">
<visible>Window.IsActive(fullscreenvideo)</visible>
<zorder>0</zorder>
<controls>
{_overlay}
</controls>
</window>
''')
