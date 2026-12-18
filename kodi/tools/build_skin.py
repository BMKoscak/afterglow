"""Builds skin.afterglow XML. Run: python3 tools/build_skin.py [--gui 5.17.0]"""
import os, sys, textwrap
from xml.dom import minidom

GUI = sys.argv[sys.argv.index('--gui') + 1] if '--gui' in sys.argv else '5.17.0'
VERSION = '1.5.0'
ROOT = os.path.join(os.path.dirname(__file__), '..', 'skin.afterglow')
XML = os.path.join(ROOT, 'xml')
os.makedirs(XML, exist_ok=True)
FILES = {}

def put(name, body):
    FILES[name] = body

def window(body, extra='', type_=None):
    t = f' type="{type_}"' if type_ else ''
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<window{t}>\n{extra}\n<controls>\n{body}\n</controls>\n</window>\n'

ACC = 'accent'
# back to whatever is playing: the video player, or the record screen for music
RESUME_PLAYER = '<onclick condition="Player.HasVideo">ActivateWindow(FullscreenVideo)</onclick><onclick condition="!Player.HasVideo">ActivateWindow(Visualisation)</onclick>'
def LOGO(l=70, t=38, h=46):
    w = round(331 * h / 83)
    return (f'<control type="image"><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height><texture>home/logo.png</texture></control>'
            f'<control type="image"><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height><texture colordiffuse="accent">home/logo-dot.png</texture></control>')
def RATING(info, vis, h=44):
    t = (h - 34) // 2
    return (f'<control type="group"><width>112</width><height>{h}</height><visible>{vis}</visible>'
            f'<control type="image"><left>0</left><top>{t}</top><width>112</width><height>34</height><texture border="14,0,14,0" colordiffuse="accent">common/tag.png</texture></control>'
            f'<control type="image"><left>18</left><top>{t + 9}</top><width>16</width><height>16</height><texture colordiffuse="onfocus">icons/star.png</texture></control>'
            f'<control type="label"><left>40</left><top>{t}</top><width>64</width><height>34</height><font>f_tag</font><textcolor>onfocus</textcolor><aligny>center</aligny><label>{info}</label></control></control>')
# --------------------------------------------------------------------------------------------
# small builders
def img(tex, l=0, t=0, w='100%', h='100%', diffuse=None, extra='', aspect=None, color=None, bg=False, vis=None, anim='', fade=None, **pos):
    a = f'<aspectratio>{aspect}</aspectratio>' if aspect else ''
    c = f' colordiffuse="{color}"' if color else ''
    d = f' diffuse="{diffuse}"' if diffuse else ''
    b = ' background="true"' if bg else ''
    v = f'<visible>{vis}</visible>' if vis else ''
    f = f'<fadetime>{fade}</fadetime>' if fade else ''
    p = ''.join(f'<{k}>{val}</{k}>' for k, val in pos.items())
    lt = (f'<left>{l}</left>' if l is not None else '') + (f'<top>{t}</top>' if t is not None else '')
    return f'<control type="image">{lt}{p}<width>{w}</width><height>{h}</height><texture{c}{d}{b}>{tex}</texture>{a}{f}{v}{extra}{anim}</control>'

def lbl(text, l=0, t=0, w=800, h=40, font='f_body', color='text', align='left', aligny='center', vis=None, extra='', scroll=False, idattr=''):
    v = f'<visible>{vis}</visible>' if vis else ''
    s = '<scroll>true</scroll>' if scroll else ''
    return f'<control type="label"{idattr}><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height><font>{font}</font><textcolor>{color}</textcolor><align>{align}</align><aligny>{aligny}</aligny>{s}<label>{text}</label>{v}{extra}</control>'

def tbox(text, l, t, w, h, font='f_body', color='muted', auto=False, vis=None, idattr='', extra=''):
    a = '<autoscroll delay="6000" time="3000" repeat="8000">true</autoscroll>' if auto else ''
    v = f'<visible>{vis}</visible>' if vis else ''
    return f'<control type="textbox"{idattr}><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height><font>{font}</font><textcolor>{color}</textcolor>{a}<label>{text}</label>{v}{extra}</control>'

def grp(inner, l=0, t=0, w=None, h=None, vis=None, anim='', idattr='', **pos):
    p = ''.join(f'<{k}>{v}</{k}>' for k, v in pos.items())
    wh = (f'<width>{w}</width>' if w else '') + (f'<height>{h}</height>' if h else '')
    v = f'<visible>{vis}</visible>' if vis else ''
    return f'<control type="group"{idattr}><left>{l}</left><top>{t}</top>{p}{wh}{v}{anim}{inner}</control>'

def anim_fade(t_in=300, t_out=200, delay=0):
    return f'<animation effect="fade" start="0" end="100" time="{t_in}" delay="{delay}">WindowOpen</animation><animation effect="fade" start="100" end="0" time="{t_out}">WindowClose</animation>'

POP = '<animation type="WindowOpen"><effect type="fade" start="0" end="100" time="260"/><effect type="zoom" start="92" end="100" center="auto" time="360" tween="back" easing="out"/></animation><animation type="WindowClose"><effect type="fade" start="100" end="0" time="180"/><effect type="zoom" start="100" end="95" center="auto" time="180"/></animation>'
VISFADE = '<animation effect="fade" time="300">VisibleChange</animation>'
RISE = lambda d=0: f'<animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="500" delay="{d}"/><effect type="slide" start="0,40" end="0,0" time="700" delay="{d}" tween="cubic" easing="out"/></animation>'

def neonbar(l, t, w, h, info=None, vis=None, idattr=''):
    """themed gradient progress bar: accent -> accent3 (two-layer trick)"""
    v = f'<visible>{vis}</visible>' if vis else ''
    return f'''<control type="progress"{idattr}><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height>
<texturebg border="3" colordiffuse="26FFFFFF">common/rr8.png</texturebg><lefttexture/><midtexture border="3" colordiffuse="{ACC}">common/rr8.png</midtexture><righttexture/>
{f'<info>{info}</info>' if info else ''}{v}</control>'''

# --------------------------------------------------------------------------------------------
# addon.xml, colors, fonts
os.makedirs(os.path.join(ROOT, 'colors'), exist_ok=True)
with open(os.path.join(ROOT, 'addon.xml'), 'w') as f:
    f.write(f'''<?xml version="1.0" encoding="UTF-8"?>
<addon id="skin.afterglow" version="{VERSION}" name="Afterglow" provider-name="Benjamin Koščak">
  <requires>
    <import addon="xbmc.gui" version="{GUI}"/>
    <import addon="screensaver.afterglow" version="1.3.0"/>
    <import addon="resource.uisounds.afterglow" version="1.0.0"/>
    <import addon="resource.images.moviegenreicons.afterglow" version="1.0.0"/>
    <import addon="resource.images.weathericons.afterglow" version="1.0.0"/>
  </requires>
  <extension point="xbmc.gui.skin" debugging="false">
    <res width="1920" height="1080" aspect="16:9" default="true" folder="xml"/>
  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="en_GB">Late Show — a cinematic Kodi skin with a marquee setup screen, an add-ons hub and its own screensaver</summary>
    <description lang="en_GB">Near-black, huge tight type, mono timecodes and one accent colour. A spotlight home with the artwork framed on the right (or full-bleed), poster walls with crisp focus rings, ticket-stub rating tags, a Now Showing ticket when a film starts, a Now Playing screen with a giant spinning record and tonearm, and a clean player OSD.[CR][CR]An empty library gets a marquee setup screen instead of a blank page. Home → Add-ons shows the add-ons you have installed. Skin settings let you pick the accent colour, the spotlight, the menu and every home row, the greeting, grain and motion. Comes with the Late Show screensaver: Now Showing, Night Clock and Turntable.</description>
    <platform>all</platform>
    <license>GPL-3.0-or-later (code), OFL-1.1 (Inter Tight, JetBrains Mono)</license>
    <website>https://thebenn.me/afterglow/</website>
    <source>https://github.com/BMKoscak/afterglow</source>
    <news>1.5.0: Afterglow music visualiser (Vinyl, Marquee, Projector) through Kodi's Shadertoy, full-screen visualiser view with a slim caption, visualiser style picker in the music controls; up/down skip tracks again on the music screen. 1.4.0: remote shortcuts (CEC colour buttons, hold OK for options, up/down in the player), Now playing in the menus, focus ready the moment a screen opens, rows on Home and Add-ons work with up/down. 1.3.1: Skin settings pages scroll with the arrow keys and mouse wheel; toggles follow the accent colour; richer Late Show sounds. 1.3.0: Late Show interface sounds (projector + vinyl), animated intro and splash, genre icons and studio stamps on info pages, weather in the top bar and a Weather screen, matching icon packs. 1.2.0: marquee setup screen for empty libraries, add-ons hub, Late Show screensaver (3 styles), much deeper skin settings, Now Showing ticket, greeting, full-bleed artwork, top-bar focus fix.</news>
    <assets>
      <icon>resources/icon.png</icon>
      <fanart>resources/fanart.jpg</fanart>
    </assets>
  </extension>
</addon>
''')

THEMES = {  # accent, accent2, accent3 (accent3 = the quiet kicker colour)
    'defaults': ('FFFF6A3D', 'FFE5542A', 'FFA6A29B'),
    'Signal': ('FF5B8CFF', 'FF3F6FE6', 'FFA6A29B'),
    'Sodium': ('FFFFB23D', 'FFE89A20', 'FFA6A29B'),
    'Mint': ('FF3DDC97', 'FF25BF7E', 'FFA6A29B'),
    'Rose': ('FFFF5A78', 'FFE5405F', 'FFA6A29B'),
}
import glob as _glob
for _f in _glob.glob(os.path.join(ROOT, 'colors', '*.xml')): os.remove(_f)
for name, (a1, a2, a3) in THEMES.items():
    with open(os.path.join(ROOT, 'colors', name + '.xml'), 'w') as f:
        f.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<colors>
  <color name="accent">{a1}</color>
  <color name="accent2">{a2}</color>
  <color name="accent3">{a3}</color>
  <color name="accentdim">40{a1[2:]}</color>
  <color name="accentsoft">26{a1[2:]}</color>
  <color name="bg">FF0A0A0A</color>
  <color name="panel">FA141413</color>
  <color name="panel2">FF1A1918</color>
  <color name="glass">FF1C1B1A</color>
  <color name="glass2">FF242321</color>
  <color name="text">FFF2F0EC</color>
  <color name="white">FFF2F0EC</color>
  <color name="black">FF000000</color>
  <color name="muted">FFA6A29B</color>
  <color name="dim">FF7F7B74</color>
  <color name="line">1FFFFFFF</color>
  <color name="gold">{a1}</color>
  <color name="green">FFF2F0EC</color>
  <color name="shade">E60A0A0A</color>
  <color name="focus">FFF2F0EC</color>
  <color name="onfocus">FF0A0A0A</color>
  <color name="invisible">00FFFFFF</color>
  <color name="bulb">FFFFCF8A</color>
</colors>
""")

FONTS = [  # name, file, size, style
    ('font10', 'InterTight-Regular', 20), ('font12', 'InterTight-Regular', 24), ('font13', 'InterTight-Regular', 28), ('font14', 'InterTight-Regular', 30),
    ('f_tiny', 'JetBrainsMono-Medium', 19, 'uppercase'), ('f_small', 'InterTight-Regular', 25), ('f_smallM', 'InterTight-Medium', 25), ('f_body', 'InterTight-Regular', 30), ('f_bodyM', 'InterTight-Medium', 30),
    ('f_bodyB', 'InterTight-SemiBold', 30), ('f_tag', 'JetBrainsMono-Medium', 21, 'uppercase'), ('f_menu', 'InterTight-Medium', 30), ('f_title', 'InterTight-Bold', 38), ('f_row', 'InterTight-SemiBold', 33),
    ('f_h2', 'InterTight-ExtraBold', 52), ('f_h1', 'InterTight-ExtraBold', 84), ('f_h1s', 'InterTight-ExtraBold', 68), ('f_hero', 'InterTight-ExtraBold', 124), ('f_huge', 'InterTight-ExtraBold', 160), ('f_clock', 'JetBrainsMono-Medium', 28), ('f_ssclock', 'JetBrainsMono-Medium', 300), ('f_ssdate', 'JetBrainsMono-Regular', 40), ('f_monoL', 'JetBrainsMono-Medium', 34), ('f_ticket', 'InterTight-ExtraBold', 46),
    ('f_key', 'InterTight-Medium', 42), ('f_mono', 'JetBrainsMono-Regular', 25), ('f_osd', 'InterTight-Bold', 44), ('f_sub', 'InterTight-SemiBold', 46), ('f_time', 'JetBrainsMono-Regular', 66),
]
fx = ''.join(f'<font><name>{n}</name><filename>{w}.ttf</filename><size>{sz}</size>{f"<style>{r[0]}</style>" if r else ""}</font>' for (n, w, sz, *r) in FONTS)
put('Font.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<fonts><fontset id="Default" idloc="31390" unicode="true">{fx}</fontset></fonts>\n')

# --------------------------------------------------------------------------------------------
# Defaults
put('Defaults.xml', '''<?xml version="1.0" encoding="UTF-8"?>
<includes>
  <default type="button"><height>76</height><font>f_bodyM</font><textcolor>text</textcolor><focusedcolor>onfocus</focusedcolor><disabledcolor>dim</disabledcolor><textoffsetx>30</textoffsetx><aligny>center</aligny>
    <texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass">common/rr16.png</texturenofocus><pulseonselect>false</pulseonselect></default>
  <default type="togglebutton"><height>76</height><font>f_bodyM</font><textcolor>text</textcolor><focusedcolor>onfocus</focusedcolor><textoffsetx>30</textoffsetx><aligny>center</aligny>
    <texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass">common/rr16.png</texturenofocus>
    <alttexturefocus border="16" colordiffuse="accent">common/rr16.png</alttexturefocus><alttexturenofocus border="16" colordiffuse="glass">common/rr16.png</alttexturenofocus></default>
  <default type="radiobutton"><height>76</height><font>f_bodyM</font><textcolor>text</textcolor><focusedcolor>white</focusedcolor><disabledcolor>dim</disabledcolor><textoffsetx>30</textoffsetx><aligny>center</aligny>
    <texturefocus border="16" colordiffuse="accentdim">common/rr16.png</texturefocus><texturenofocus/>
    <textureradioonfocus colordiffuse="accent">common/toggle-on.png</textureradioonfocus><textureradioonnofocus colordiffuse="accent">common/toggle-on.png</textureradioonnofocus>
    <textureradioofffocus>common/toggle-off.png</textureradioofffocus><textureradiooffnofocus>common/toggle-off.png</textureradiooffnofocus>
    <textureradioondisabled colordiffuse="66FFFFFF">common/toggle-on.png</textureradioondisabled><textureradiooffdisabled colordiffuse="66FFFFFF">common/toggle-off.png</textureradiooffdisabled>
    <radiowidth>72</radiowidth><radioheight>39</radioheight></default>
  <default type="label"><font>f_body</font><textcolor>text</textcolor><aligny>center</aligny></default>
  <default type="fadelabel"><font>f_body</font><textcolor>text</textcolor><scrollspeed>40</scrollspeed></default>
  <default type="textbox"><font>f_body</font><textcolor>muted</textcolor></default>
  <default type="edit"><height>76</height><font>f_bodyM</font><textcolor>text</textcolor><focusedcolor>white</focusedcolor><textoffsetx>30</textoffsetx><aligny>center</aligny>
    <texturefocus border="16" colordiffuse="accentdim">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass">common/rr16.png</texturenofocus></default>
  <default type="spincontrolex"><height>76</height><font>f_bodyM</font><textcolor>text</textcolor><focusedcolor>white</focusedcolor><textoffsetx>30</textoffsetx><aligny>center</aligny>
    <texturefocus border="16" colordiffuse="accentdim">common/rr16.png</texturefocus><texturenofocus/>
    <textureup colordiffuse="muted">icons/chev-r.png</textureup><textureupfocus colordiffuse="white">icons/chev-r.png</textureupfocus>
    <texturedown colordiffuse="muted">icons/back.png</texturedown><texturedownfocus colordiffuse="white">icons/back.png</texturedownfocus>
    <textureupdisabled colordiffuse="33FFFFFF">icons/chev-r.png</textureupdisabled><texturedowndisabled colordiffuse="33FFFFFF">icons/back.png</texturedowndisabled>
    <spinwidth>34</spinwidth><spinheight>34</spinheight><spinposx>-24</spinposx></default>
  <default type="sliderex"><height>76</height><font>f_bodyM</font><textcolor>text</textcolor><textoffsetx>30</textoffsetx>
    <texturefocus border="16" colordiffuse="accentdim">common/rr16.png</texturefocus><texturenofocus/>
    <texturesliderbar border="3" colordiffuse="33FFFFFF">common/rr8.png</texturesliderbar><textureslidernib>common/nib.png</textureslidernib><textureslidernibfocus colordiffuse="accent">common/nib.png</textureslidernibfocus>
    <sliderwidth>300</sliderwidth><sliderheight>10</sliderheight></default>
  <default type="slider"><texturesliderbar border="3" colordiffuse="33FFFFFF">common/rr8.png</texturesliderbar><textureslidernib>common/nib.png</textureslidernib><textureslidernibfocus colordiffuse="accent">common/nib.png</textureslidernibfocus></default>
  <default type="scrollbar"><width>8</width><texturesliderbackground border="4" colordiffuse="0FFFFFFF">common/rr8.png</texturesliderbackground>
    <texturesliderbar border="4" colordiffuse="33FFFFFF">common/rr8.png</texturesliderbar><texturesliderbarfocus border="4" colordiffuse="accent">common/rr8.png</texturesliderbarfocus><showonepage>false</showonepage><orientation>vertical</orientation></default>
  <default type="list"><scrolltime tween="cubic" easing="out">320</scrolltime></default>
  <default type="fixedlist"><scrolltime tween="cubic" easing="out">320</scrolltime></default>
  <default type="panel"><scrolltime tween="cubic" easing="out">320</scrolltime></default>
  <default type="grouplist"><scrolltime tween="cubic" easing="out">320</scrolltime></default>
  <default type="image"><aspectratio>stretch</aspectratio></default>
  <default type="progress"><texturebg colordiffuse="38FFFFFF">common/white.png</texturebg><midtexture colordiffuse="accent">common/white.png</midtexture></default>
</includes>
''')

# --------------------------------------------------------------------------------------------
# Includes: variables + shared blocks
HOME_LISTS = {  # id: (title, content path, card style, target)
    5101: ('Continue Watching', 'special://skin/playlists/inprogress_movies.xsp', 'wide', 'videos'),
    5102: ('Keep Watching Your Shows', 'special://skin/playlists/inprogress_episodes.xsp', 'wide', 'videos'),
    5103: ('Recently Added Movies', 'videodb://recentlyaddedmovies/', 'poster', 'videos'),
    5104: ('New Episodes', 'videodb://recentlyaddedepisodes/', 'wide', 'videos'),
    5105: ('Your Shows', 'special://skin/playlists/shows_recent.xsp', 'poster', 'videos'),
    5106: ('Critically Acclaimed', 'special://skin/playlists/toprated.xsp', 'poster', 'videos'),
    5107: ('Unwatched Movies', 'special://skin/playlists/unwatched_movies.xsp', 'poster', 'videos'),
    5108: ('Jump Back Into Music', 'musicdb://recentlyplayedalbums/', 'square', 'music'),
    5109: ('New Music', 'musicdb://recentlyaddedalbums/', 'square', 'music'),
    5110: ('Music Videos', 'videodb://recentlyaddedmusicvideos/', 'wide', 'videos'),
}
SPOT = 5000
HOME_IDS = [SPOT] + list(HOME_LISTS)

EXPS = {}
def has(label):
    """turn '$INFO[X]...' into a non-empty condition on the first infolabel"""
    import re
    m = re.findall(r'\$INFO\[([^\],]+)', label)
    return ' | '.join(f'!String.IsEmpty({x})' for x in m[:1]) or 'false'
def home_var(name, expr_for):
    vals = ''.join(f'<value condition="Control.HasFocus({i})">{expr_for(i)}</value>' for i in HOME_IDS[1:])
    rows = ' | '.join(f'Control.HasFocus({i})' for i in HOME_IDS[1:])
    conds = ' | '.join(f'[Control.HasFocus({i}) + [{has(expr_for(i))}]]' for i in HOME_IDS[1:])
    EXPS['Has' + name] = f'{conds} | [![{rows}] + [{has(expr_for(SPOT))}]]'
    return f'<variable name="{name}">{vals}<value>{expr_for(SPOT)}</value></variable>'

CI = lambda i, x: f'$INFO[Container({i}).ListItem.{x}]'
VARS = []
VARS.append(home_var('HomeFanart', lambda i: f'{CI(i, "Art(fanart)")}' if i not in (5102, 5104) else CI(i, 'Art(tvshow.fanart)')))
VARS.append(home_var('HomeLogo', lambda i: CI(i, 'Art(clearlogo)') if i not in (5102, 5104) else CI(i, 'Art(tvshow.clearlogo)')))
VARS.append(home_var('HomeTitle', lambda i: CI(i, 'TVShowTitle') if i in (5102, 5104) else (CI(i, 'Label') if i in (5108, 5109) else CI(i, 'Title'))))
VARS.append(home_var('HomePlot', lambda i: CI(i, 'Plot') if i not in (5108, 5109) else f'$INFO[Container({i}).ListItem.Property(Album_Description)]'))
VARS.append(home_var('HomeYear', lambda i: CI(i, 'Year')))
VARS.append(home_var('HomeRating', lambda i: f'$INFO[Container({i}).ListItem.Rating]'))
VARS.append(home_var('HomeMpaa', lambda i: CI(i, 'MPAA')))
VARS.append(home_var('HomeGenre', lambda i: CI(i, 'Genre')))
def kick(i):
    if i in (5102, 5104): return f'Episode · S$INFO[Container({i}).ListItem.Season]E$INFO[Container({i}).ListItem.Episode] · $INFO[Container({i}).ListItem.Title]'
    if i in (5108, 5109): return f'Album · $INFO[Container({i}).ListItem.Artist]'
    if i == 5110: return f'Music Video · $INFO[Container({i}).ListItem.Artist]'
    if i == 5105: return f'Series$INFO[Container({i}).ListItem.Genre, · ]'
    return f'Film$INFO[Container({i}).ListItem.Genre, · ]'
VARS.append(home_var('HomeKicker', kick))
VARS.append(home_var('HomeDuration', lambda i: f'$INFO[Container({i}).ListItem.Duration(h)]' if False else CI(i, 'Duration')))
VARS.append('''<variable name="PosterArt"><value condition="!String.IsEmpty(ListItem.Art(poster))">$INFO[ListItem.Art(poster)]</value><value condition="!String.IsEmpty(ListItem.Art(tvshow.poster))">$INFO[ListItem.Art(tvshow.poster)]</value><value>$INFO[ListItem.Art(thumb)]</value></variable>''')
VARS.append('''<variable name="WideArt"><value condition="String.IsEqual(ListItem.DBType,episode) + !String.IsEmpty(ListItem.Art(thumb))">$INFO[ListItem.Art(thumb)]</value><value condition="!String.IsEmpty(ListItem.Art(landscape))">$INFO[ListItem.Art(landscape)]</value><value condition="!String.IsEmpty(ListItem.Art(fanart))">$INFO[ListItem.Art(fanart)]</value><value condition="!String.IsEmpty(ListItem.Art(tvshow.fanart))">$INFO[ListItem.Art(tvshow.fanart)]</value><value>$INFO[ListItem.Art(thumb)]</value></variable>''')
VARS.append('''<variable name="SquareArt"><value condition="!String.IsEmpty(ListItem.Art(thumb))">$INFO[ListItem.Art(thumb)]</value><value>$INFO[ListItem.Icon]</value></variable>''')
VARS.append('''<variable name="ListFanart"><value condition="!String.IsEmpty(ListItem.Art(fanart))">$INFO[ListItem.Art(fanart)]</value><value condition="!String.IsEmpty(ListItem.Art(tvshow.fanart))">$INFO[ListItem.Art(tvshow.fanart)]</value><value condition="!String.IsEmpty(ListItem.Art(artist.fanart))">$INFO[ListItem.Art(artist.fanart)]</value><value condition="!String.IsEmpty(Container.Art(fanart))">$INFO[Container.Art(fanart)]</value><value condition="!String.IsEmpty(Container.Art(tvshow.fanart))">$INFO[Container.Art(tvshow.fanart)]</value></variable>''')
VARS.append('''<variable name="ListLogo"><value condition="!String.IsEmpty(ListItem.Art(clearlogo))">$INFO[ListItem.Art(clearlogo)]</value><value condition="!String.IsEmpty(ListItem.Art(tvshow.clearlogo))">$INFO[ListItem.Art(tvshow.clearlogo)]</value></variable>''')
VARS.append('''<variable name="ListTitle"><value condition="String.IsEqual(ListItem.DBType,episode) | String.IsEqual(ListItem.DBType,season)">$INFO[ListItem.TVShowTitle]</value><value condition="!String.IsEmpty(ListItem.Title)">$INFO[ListItem.Title]</value><value>$INFO[ListItem.Label]</value></variable>''')
VARS.append('''<variable name="ListKicker"><value condition="String.IsEqual(ListItem.DBType,movie)">Film$INFO[ListItem.Genre, · ]</value><value condition="String.IsEqual(ListItem.DBType,tvshow)">Series$INFO[ListItem.Genre, · ]</value><value condition="String.IsEqual(ListItem.DBType,season)">$INFO[ListItem.Label]$INFO[ListItem.Property(TotalEpisodes), · , episodes]</value><value condition="String.IsEqual(ListItem.DBType,episode)">S$INFO[ListItem.Season]E$INFO[ListItem.Episode]$INFO[ListItem.Title, · ]</value><value condition="String.IsEqual(ListItem.DBType,musicvideo)">Music Video$INFO[ListItem.Artist, · ]</value><value condition="String.IsEqual(ListItem.DBType,album)">Album$INFO[ListItem.Artist, · ]</value><value condition="String.IsEqual(ListItem.DBType,artist)">Artist$INFO[ListItem.Genre, · ]</value><value condition="String.IsEqual(ListItem.DBType,set)">Collection</value><value>$INFO[Container.FolderName]</value></variable>''')
VARS.append('''<variable name="ListPlot"><value condition="!String.IsEmpty(ListItem.Plot)">$INFO[ListItem.Plot]</value><value condition="!String.IsEmpty(ListItem.Property(Album_Description))">$INFO[ListItem.Property(Album_Description)]</value><value condition="!String.IsEmpty(ListItem.Property(Artist_Description))">$INFO[ListItem.Property(Artist_Description)]</value><value>$INFO[ListItem.PlotOutline]</value></variable>''')
VARS.append('''<variable name="PlayLabel"><value condition="ListItem.IsFolder | String.IsEqual(ListItem.DBType,tvshow) | String.IsEqual(ListItem.DBType,season) | String.IsEqual(ListItem.DBType,set)">Browse</value><value condition="Integer.IsGreater(ListItem.PercentPlayed,0)">Resume</value><value>Play</value></variable>''')
VARS.append('''<variable name="NowArt"><value condition="!String.IsEmpty(Player.Art(fanart))">$INFO[Player.Art(fanart)]</value><value condition="!String.IsEmpty(Player.Art(artist.fanart))">$INFO[Player.Art(artist.fanart)]</value><value>$INFO[Player.Art(thumb)]</value></variable>''')
VARS.append('''<variable name="VideoTitle"><value condition="VideoPlayer.Content(episodes)">$INFO[VideoPlayer.TVShowTitle]</value><value condition="VideoPlayer.Content(musicvideos)">$INFO[VideoPlayer.Artist]</value><value>$INFO[VideoPlayer.Title]</value></variable>''')
VARS.append('''<variable name="VideoSub"><value condition="VideoPlayer.Content(episodes)">S$INFO[VideoPlayer.Season]E$INFO[VideoPlayer.Episode] · $INFO[VideoPlayer.Title]</value><value condition="VideoPlayer.Content(musicvideos)">$INFO[VideoPlayer.Title]</value><value>$INFO[VideoPlayer.Year]$INFO[VideoPlayer.Genre, · ]</value></variable>''')
VARS.append('''<variable name="VideoLogo"><value condition="!String.IsEmpty(Player.Art(clearlogo))">$INFO[Player.Art(clearlogo)]</value><value condition="!String.IsEmpty(Player.Art(tvshow.clearlogo))">$INFO[Player.Art(tvshow.clearlogo)]</value></variable>''')
VARS.append('''<variable name="VideoFanart"><value condition="!String.IsEmpty(Player.Art(fanart))">$INFO[Player.Art(fanart)]</value><value>$INFO[Player.Art(tvshow.fanart)]</value></variable>''')

EXPS['HasListLogo'] = '!String.IsEmpty(ListItem.Art(clearlogo)) | !String.IsEmpty(ListItem.Art(tvshow.clearlogo))'
EXPS['HasVideoLogo'] = '!String.IsEmpty(Player.Art(clearlogo)) | !String.IsEmpty(Player.Art(tvshow.clearlogo))'
EXPS['HasListFanart'] = '!String.IsEmpty(ListItem.Art(fanart)) | !String.IsEmpty(ListItem.Art(tvshow.fanart)) | !String.IsEmpty(ListItem.Art(artist.fanart)) | !String.IsEmpty(Container.Art(fanart)) | !String.IsEmpty(Container.Art(tvshow.fanart))'
INCLUDES = []
# ambient + fanart backdrop
INCLUDES.append(f'''<include name="Backdrop"><param name="art"/><param name="ph" default="560"/><param name="show" default="false"/><definition>
{img('common/white.png', color='bg')}
<control type="group"><left>0</left><top>0</top><width>1920</width><height>1080</height><visible>[$PARAM[show]] + Skin.HasSetting(fullbleed)</visible>
 <control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><texture background="true">$PARAM[art]</texture><aspectratio>scale</aspectratio><fadetime>600</fadetime>
  <animation effect="zoom" start="100" end="106" center="960,400" time="30000" tween="sine" easing="inout" pulse="true" condition="!Skin.HasSetting(nomotion)">Conditional</animation>
  <animation effect="fade" start="0" end="100" time="800">WindowOpen</animation></control>
 <control type="image"><left>0</left><top>0</top><width>1500</width><height>1080</height><texture colordiffuse="F00A0A0A">common/grad-left.png</texture></control>
 <control type="image"><left>0</left><top>380</top><width>1920</width><height>700</height><texture colordiffuse="FF0A0A0A">common/grad-down.png</texture></control>
</control>
<control type="group"><left>760</left><top>112</top><width>1160</width><height>$PARAM[ph]</height><visible>[$PARAM[show]] + !Skin.HasSetting(fullbleed)</visible>
 <control type="image"><left>0</left><top>0</top><width>1160</width><height>$PARAM[ph]</height><texture colordiffuse="panel2">common/white.png</texture></control>
 <control type="image"><left>0</left><top>0</top><width>1160</width><height>$PARAM[ph]</height><texture background="true">$PARAM[art]</texture><aspectratio>scale</aspectratio><fadetime>600</fadetime>
  <animation effect="zoom" start="100" end="108" center="580,240" time="30000" tween="sine" easing="inout" pulse="true" condition="!Skin.HasSetting(nomotion)">Conditional</animation>
  <animation effect="fade" start="0" end="100" time="800">WindowOpen</animation></control>
 <control type="image"><left>0</left><top>0</top><width>3</width><height>$PARAM[ph]</height><texture colordiffuse="accent">common/white.png</texture>
  <animation effect="zoom" start="100,0" end="100,100" center="0,0" time="900" tween="cubic" easing="out">WindowOpen</animation></control>
</control>
{img('common/grain.png', color='4DFFFFFF', vis='!Skin.HasSetting(nograin)')}
</definition></include>''')

INCLUDES.append(f'''<include name="Clock"><definition>
<control type="group"><right>70</right><top>34</top><width>420</width><height>60</height>
{lbl('$INFO[System.Time]', l=0, t=4, w=420, h=40, font='f_clock', align='right')}
{lbl('$INFO[System.Date(DDD d MMM)]', l=0, t=42, w=420, h=30, font='f_tiny', color='muted', align='right')}
</control></definition></include>''')

INCLUDES.append(f'''<include name="TopBar"><param name="title"/><param name="sub" default=""/><definition>
<control type="group"><animation effect="slide" start="0,-60" end="0,0" time="500" tween="cubic" easing="out">WindowOpen</animation><animation effect="fade" start="0" end="100" time="400">WindowOpen</animation>
{img('common/grad-up.png', h=180, color='E60A0A0A')}
{LOGO(70, 39)}
{img('common/white.png', l=286, t=44, w=2, h=36, color='line')}
{lbl('$PARAM[title]', l=310, t=30, w=900, h=50, font='f_title', color='text')}
{lbl('$PARAM[sub]', l=312, t=76, w=1000, h=30, font='f_tiny', color='muted')}
<include>Clock</include></control></definition></include>''')

# Now playing pill (music) for home + library
INCLUDES.append(f'''<include name="NowPlayingPill"><definition>
<control type="group"><right>70</right><bottom>40</bottom><width>560</width><height>110</height>
 <visible>Player.HasAudio + !Window.IsVisible(visualisation)</visible>
 <animation effect="slide" start="0,200" end="0,0" time="500" tween="back" easing="out">Visible</animation><animation effect="slide" start="0,0" end="0,200" time="300">Hidden</animation>
 {img('frames/shadow.png', l=-40, t=-30, w=640, h=170, extra='', color='CC000000')}
 <control type="image"><left>0</left><top>0</top><width>560</width><height>110</height><texture border="24" colordiffuse="panel">common/rr24.png</texture></control>
 <control type="image"><left>15</left><top>15</top><width>80</width><height>80</height><texture diffuse="masks/thumb.png">$INFO[Player.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
 {lbl('$INFO[MusicPlayer.Title]', l=112, t=16, w=330, h=40, font='f_bodyB', scroll=True)}
 {lbl('$INFO[MusicPlayer.Artist]', l=112, t=52, w=330, h=32, font='f_small', color='muted')}
 {lbl('$INFO[Player.TimeRemaining(mm:ss)]', l=420, t=52, w=120, h=32, font='f_mono', color='dim', align='right')}
 {img('icons/pause.png', l=480, t=18, w=40, h=40, vis='!Player.Paused')}{img('icons/play.png', l=480, t=18, w=40, h=40, vis='Player.Paused')}
 <control type="progress"><left>112</left><top>92</top><width>428</width><height>5</height><info>Player.Progress</info></control>
</control></definition></include>''')

# section heading inside grouplists
def row_label(text, vis):
    return f'<control type="label"><width>1700</width><height>66</height><left>96</left><font>f_row</font><textcolor>text</textcolor><aligny>bottom</aligny><label>{text}</label><visible>{vis}</visible></control>'

# ---------- item layouts ----------
def poster_layout(cid, w=236, h=354, pad_l=14, pad_t=34, caption=False, item_w=None, item_h=None):
    W = item_w or w + pad_l * 2
    H = item_h or h + pad_t * 2 + (70 if caption else 30)
    art = f'''<control type="image"><left>{pad_l}</left><top>{pad_t}</top><width>{w}</width><height>{h}</height><texture border="16" colordiffuse="panel2">common/rr16.png</texture></control>
  <control type="group"><left>{pad_l}</left><top>{pad_t}</top><width>{w}</width><height>{h}</height><visible>String.IsEmpty(ListItem.Art(poster)) + String.IsEmpty(ListItem.Art(tvshow.poster))</visible>
    {img('common/white.png', color='FF1F4A4A')}{img('icons/film.png', l=w-60, t=20, w=36, h=36, color='66FFFFFF')}
    {tbox('$INFO[ListItem.Label]', 20, h-150, w-40, 130, font='f_bodyB', color='text')}</control>
  <control type="image"><left>{pad_l}</left><top>{pad_t}</top><width>{w}</width><height>{h}</height><texture diffuse="masks/poster.png" background="true">$VAR[PosterArt]</texture><aspectratio>scale</aspectratio><fadetime>200</fadetime></control>'''
    badges = f'''<control type="group"><left>{pad_l + w - 46}</left><top>{pad_t + 12}</top><visible>Integer.IsGreater(ListItem.PlayCount,0) | String.IsEqual(ListItem.Overlay,OverlayWatched.png)</visible>
      {img('common/circle.png', w=34, h=34, color='green')}{img('icons/check.png', l=6, t=6, w=22, h=22, color='FF0A0A0A')}</control>
    <control type="group"><left>{pad_l + w - 68}</left><top>{pad_t + 12}</top><visible>Integer.IsGreater(ListItem.Property(UnWatchedEpisodes),0)</visible>
      <control type="image"><width>56</width><height>34</height><texture border="14,0,14,0" colordiffuse="accent">common/tag.png</texture></control>{lbl('$INFO[ListItem.Property(UnWatchedEpisodes)]', w=56, h=34, font='f_tag', color='onfocus', align='center')}</control>
    <control type="progress"><left>{pad_l + 12}</left><top>{pad_t + h - 18}</top><width>{w - 24}</width><height>4</height><info>ListItem.PercentPlayed</info><visible>Integer.IsGreater(ListItem.PercentPlayed,0)</visible></control>'''
    cap = lbl('$INFO[ListItem.Label]', l=pad_l, t=pad_t + h + 10, w=w, h=34, font='f_smallM', color='muted') + lbl('$INFO[ListItem.Year]', l=pad_l, t=pad_t + h + 40, w=w, h=28, font='f_tiny', color='dim') if caption else ''
    capf = lbl('$INFO[ListItem.Label]', l=pad_l - 6, t=pad_t + h + 16, w=w + 12, h=34, font='f_smallM', color='white', scroll=True) + lbl('$INFO[ListItem.Year]', l=pad_l - 6, t=pad_t + h + 46, w=w + 12, h=28, font='f_tiny', color='muted') if caption else ''
    zoom = f'<animation effect="zoom" start="100" end="107" center="{pad_l + w // 2},{pad_t + h // 2}" time="320" tween="back" easing="out">Focus</animation><animation effect="zoom" start="107" end="100" center="{pad_l + w // 2},{pad_t + h // 2}" time="200">Unfocus</animation>'
    glow = f'<control type="image"><left>{pad_l - 48}</left><top>{pad_t - 48}</top><width>{w + 96}</width><height>{h + 96}</height><texture border="70" colordiffuse="focus">frames/glow.png</texture><visible>Control.HasFocus({cid})</visible><animation effect="fade" start="0" end="100" time="300">Visible</animation></control>'
    shadow = f'<control type="image"><left>{pad_l - 30}</left><top>{pad_t - 10}</top><width>{w + 60}</width><height>{h + 60}</height><texture border="70" colordiffuse="CC000000">frames/shadow.png</texture></control>'
    return f'''<itemlayout width="{W}" height="{H}">{shadow}{art}{badges}{cap}</itemlayout>
<focusedlayout width="{W}" height="{H}"><control type="group">{zoom}{shadow}{glow}{art}{badges}</control>{capf}</focusedlayout>'''

def wide_layout(cid, w=400, h=225, pad_l=14, pad_t=34, title=True):
    W, H = w + pad_l * 2, h + pad_t * 2 + 40
    art = f'''<control type="image"><left>{pad_l}</left><top>{pad_t}</top><width>{w}</width><height>{h}</height><texture border="16" colordiffuse="panel2">common/rr16.png</texture></control>
  <control type="image"><left>{pad_l}</left><top>{pad_t}</top><width>{w}</width><height>{h}</height><texture diffuse="masks/wide.png" background="true">$VAR[WideArt]</texture><aspectratio>scale</aspectratio><fadetime>200</fadetime></control>
  <control type="image"><left>{pad_l}</left><top>{pad_t + h - 130}</top><width>{w}</width><height>130</height><texture diffuse="masks/wide.png" colordiffuse="E6000000">common/grad-down.png</texture></control>
  {lbl('$VAR[ListTitle]', l=pad_l + 20, t=pad_t + h - 86, w=w - 40, h=36, font='f_bodyB', color='white') if title else ''}
  {lbl('$INFO[ListItem.Season,S,]$INFO[ListItem.Episode,E, · ]$INFO[ListItem.Title]', l=pad_l + 20, t=pad_t + h - 54, w=w - 40, h=30, font='f_small', color='muted', vis='String.IsEqual(ListItem.DBType,episode)')}
  {lbl('$INFO[ListItem.Artist]', l=pad_l + 20, t=pad_t + h - 54, w=w - 40, h=30, font='f_small', color='muted', vis='String.IsEqual(ListItem.DBType,musicvideo)')}
  {lbl('$INFO[ListItem.Year]$INFO[ListItem.Duration, · ]', l=pad_l + 20, t=pad_t + h - 54, w=w - 40, h=30, font='f_small', color='muted', vis='String.IsEqual(ListItem.DBType,movie)')}
  <control type="progress"><left>{pad_l + 20}</left><top>{pad_t + h - 16}</top><width>{w - 40}</width><height>4</height><info>ListItem.PercentPlayed</info><visible>Integer.IsGreater(ListItem.PercentPlayed,0)</visible></control>
  <control type="group"><left>{pad_l + w - 46}</left><top>{pad_t + 12}</top><visible>Integer.IsGreater(ListItem.PlayCount,0)</visible>{img('common/circle.png', w=34, h=34, color='green')}{img('icons/check.png', l=6, t=6, w=22, h=22, color='FF0A0A0A')}</control>'''
    zoom = f'<animation effect="zoom" start="100" end="106" center="{pad_l + w // 2},{pad_t + h // 2}" time="320" tween="back" easing="out">Focus</animation><animation effect="zoom" start="106" end="100" center="{pad_l + w // 2},{pad_t + h // 2}" time="200">Unfocus</animation>'
    glow = f'<control type="image"><left>{pad_l - 48}</left><top>{pad_t - 48}</top><width>{w + 96}</width><height>{h + 96}</height><texture border="70" colordiffuse="focus">frames/glow.png</texture><visible>Control.HasFocus({cid})</visible></control>'
    play = f'<control type="group"><left>{pad_l + w // 2 - 34}</left><top>{pad_t + h // 2 - 50}</top><visible>Control.HasFocus({cid})</visible><animation effect="zoom" start="40" end="100" center="34,34" time="400" tween="back" easing="out">Visible</animation>{img("common/circle.png", w=68, h=68, color="CC000000")}{img("common/circle-stroke.png", w=68, h=68, color="white")}{img("icons/play.png", l=20, t=18, w=32, h=32)}</control>'
    shadow = f'<control type="image"><left>{pad_l - 30}</left><top>{pad_t - 10}</top><width>{w + 60}</width><height>{h + 60}</height><texture border="70" colordiffuse="CC000000">frames/shadow.png</texture></control>'
    return f'''<itemlayout width="{W}" height="{H}">{shadow}{art}</itemlayout>
<focusedlayout width="{W}" height="{H}"><control type="group">{zoom}{shadow}{glow}{art}{play}</control></focusedlayout>'''

def square_layout(cid, w=236, pad_l=14, pad_t=34, circle=False):
    W, H = w + pad_l * 2, w + pad_t * 2 + 80
    mask = 'masks/circle.png' if circle else 'masks/square.png'
    base = 'common/circle.png' if circle else 'common/rr16.png'
    art = f'''<control type="image"><left>{pad_l}</left><top>{pad_t}</top><width>{w}</width><height>{w}</height><texture border="{0 if circle else 16}" colordiffuse="panel2">{base}</texture></control>
  {img('icons/music.png', l=pad_l + w // 2 - 36, t=pad_t + w // 2 - 36, w=72, h=72, color='40FFFFFF')}
  <control type="image"><left>{pad_l}</left><top>{pad_t}</top><width>{w}</width><height>{w}</height><texture diffuse="{mask}" background="true">$VAR[SquareArt]</texture><aspectratio>scale</aspectratio><fadetime>200</fadetime></control>'''
    cap = lbl('$INFO[ListItem.Label]', l=pad_l, t=pad_t + w + 12, w=w, h=34, font='f_smallM', color='text', align='center' if circle else 'left') + lbl('$INFO[ListItem.Label2]', l=pad_l, t=pad_t + w + 44, w=w, h=28, font='f_tiny', color='muted', align='center' if circle else 'left')
    capf = lbl('$INFO[ListItem.Label]', l=pad_l, t=pad_t + w + 16, w=w, h=34, font='f_smallM', color='white', align='center' if circle else 'left', scroll=True) + lbl('$INFO[ListItem.Label2]', l=pad_l, t=pad_t + w + 48, w=w, h=28, font='f_tiny', color='muted', align='center' if circle else 'left')
    zoom = f'<animation effect="zoom" start="100" end="107" center="{pad_l + w // 2},{pad_t + w // 2}" time="320" tween="back" easing="out">Focus</animation><animation effect="zoom" start="107" end="100" center="{pad_l + w // 2},{pad_t + w // 2}" time="200">Unfocus</animation>'
    gtex = 'frames/glow-round.png' if circle else 'frames/glow.png'
    gb = 168 if circle else 70
    glow = f'<control type="image"><left>{pad_l - 48}</left><top>{pad_t - 48}</top><width>{w + 96}</width><height>{w + 96}</height><texture border="{gb}" colordiffuse="focus">{gtex}</texture><visible>Control.HasFocus({cid})</visible></control>'
    return f'''<itemlayout width="{W}" height="{H}">{art}{cap}</itemlayout>
<focusedlayout width="{W}" height="{H}"><control type="group">{zoom}{glow}{art}</control>{capf}</focusedlayout>'''

# --------------------------------------------------------------------------------------------
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'home_v12.py')).read())
# HOME
import re as _re_home
def row_nav(i, order, first_up):
    """explicit up/down between rows, skipping rows that are hidden (empty or switched off)"""
    k = order.index(i)
    def chain(tag, cands, fallback=None):
        out = ''
        for j, c in enumerate(cands):
            cond = ' + '.join([f'Control.IsVisible({c})'] + [f'!Control.IsVisible({p})' for p in cands[:j]])
            out += f'<{tag} condition="{cond}">{c}</{tag}>'
        if fallback:
            cond = ' + '.join(f'!Control.IsVisible({p})' for p in cands) or 'true'
            out += f'<{tag} condition="{cond}">{fallback}</{tag}>'
        return out
    return chain('ondown', order[k + 1:]) + chain('onup', list(reversed(order[:k])), first_up)


def home_row(i):
    title, path, style, target = HOME_LISTS[i]
    vis = f'[Integer.IsGreater(Container({i}).NumItems,0) | Container({i}).IsUpdating] + !Skin.HasSetting(hiderow_{i})'
    if style == 'poster': lay, h = poster_layout(i), 354 + 68 + 30
    elif style == 'wide': lay, h = wide_layout(i), 225 + 68 + 40
    else: lay, h = square_layout(i), 236 + 68 + 80
    nav = row_nav(i, list(HOME_LISTS), 'TOP')
    # top of the rows: the spotlight if it has films, otherwise the menu
    nav = _re_home.sub(r'<onup condition="([^"]*)">TOP</onup>',
                       lambda m: f'<onup condition="{m.group(1)} + Integer.IsGreater(Container({SPOT}).NumItems,0)">{SPOT}</onup>'
                                 f'<onup condition="{m.group(1)} + !Integer.IsGreater(Container({SPOT}).NumItems,0)">9000</onup>', nav)
    # rows are wrapped in their own group: the grouplist rewrites up/down of its direct children,
    # and the title label between two lists would otherwise dead-end the remote
    return f'''<control type="group"><width>1920</width><height>{66 + h}</height><visible>{vis}</visible>
<control type="label"><left>96</left><top>0</top><width>1700</width><height>66</height><font>f_row</font><textcolor>text</textcolor><aligny>center</aligny><label>{title}</label></control>
<control type="list" id="{i}"><left>82</left><top>66</top><width>1838</width><height>{h}</height><orientation>horizontal</orientation>
 <onclick condition="String.IsEqual(Container({i}).ListItem.DBType,album)">ActivateWindow(Music,$INFO[Container({i}).ListItem.FolderPath],return)</onclick>
 <onback>SetFocus(9000)</onback>{nav}
 <visible>{vis}</visible><preloaditems>2</preloaditems>
 {lay}
 <content target="{target}" limit="25">{path}</content>
</control></control>'''

home_rows = ''.join(home_row(i) for i in HOME_LISTS)
first_row = list(HOME_LISTS)[0]
MENU = [  # label, onclick, hide-setting
    ('$LOCALIZE[342]', 'ActivateWindow(Videos,videodb://movies/titles/,return)', 'movies'),
    ('$LOCALIZE[20343]', 'ActivateWindow(Videos,videodb://tvshows/titles/,return)', 'tvshows'),
    ('$LOCALIZE[2]', 'ActivateWindow(Music,musicdb://,return)', 'music'),
    ('$LOCALIZE[20389]', 'ActivateWindow(Videos,videodb://musicvideos/titles/,return)', 'musicvideos'),
    ('$LOCALIZE[1036]', 'ActivateWindow(favourites)', 'favourites'),
    ('$LOCALIZE[24001]', 'ActivateWindow(1120)', 'addons'),
]
menu_btns = ''.join(f'''<control type="button" id="{9001 + k}"><width>auto</width><height>70</height><font>f_menu</font><label>{lab}</label><textoffsetx>14</textoffsetx><textcolor>muted</textcolor><focusedcolor>white</focusedcolor>
<texturefocus border="8,0,8,10" colordiffuse="accent">common/underline.png</texturefocus><texturenofocus/><onclick>{oc}</onclick><visible>!Skin.HasSetting(hidemenu_{hid})</visible></control>''' for k, (lab, oc, hid) in enumerate(MENU))
icon_btn = lambda cid, ic, oc, tip: f'''<control type="button" id="{cid}"><width>64</width><height>64</height><label>{tip}</label><textcolor>invisible</textcolor><focusedcolor>invisible</focusedcolor>
<texturefocus colordiffuse="accent">common/circle.png</texturefocus><texturenofocus/><onclick>{oc}</onclick></control>
<control type="image"><width>64</width><height>64</height><left>-64</left></control>'''

ROW_UP_HERO = f'Control.HasFocus({SPOT}) | ControlGroup(9000).HasFocus | ControlGroup(9100).HasFocus'
put('Home.xml', window(f'''
<include content="Backdrop"><param name="art" value="$VAR[HomeFanart]"/><param name="ph" value="460"/><param name="show" value="$EXP[HasHomeFanart]"/></include>

<!-- hero info -->
<control type="group"><left>96</left><top>-30</top><visible>!$EXP[EmptyLibrary]</visible>
 <control type="label"><left>0</left><top>214</top><width>1100</width><height>50</height><font>f_title</font><textcolor>muted</textcolor><label>$VAR[Greeting]$INFO[Skin.String(greetname),$COMMA ,].</label>
  <visible>!Skin.HasSetting(nogreeting) + [{ROW_UP_HERO}]</visible><animation effect="fade" time="300">VisibleChange</animation></control>
 <animation effect="slide" start="0,0" end="0,-160" time="500" tween="cubic" easing="out" condition="![{ROW_UP_HERO}]">Conditional</animation>
 <animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="700" delay="200"/><effect type="slide" start="-60,0" end="0,0" time="800" delay="200" tween="cubic" easing="out"/></animation>
 <visible>!String.IsEmpty($VAR[HomeTitle])</visible>
 <control type="group"><top>300</top>
  <animation effect="fade" start="0" end="100" time="450" condition="Container({SPOT}).OnNext | Container({SPOT}).OnPrevious">Conditional</animation>
  <animation effect="slide" start="-50,0" end="0,0" time="600" tween="cubic" easing="out" condition="Container({SPOT}).OnNext | Container({SPOT}).OnPrevious">Conditional</animation>
  {img('common/circle.png', l=0, t=13, w=11, h=11, color='accent')}
  {lbl('$VAR[HomeKicker]', l=24, t=0, w=1100, h=36, font='f_tag', color='accent3')}
  <control type="image"><left>0</left><top>50</top><width>600</width><height>190</height><texture fallback="">$VAR[HomeLogo]</texture><aspectratio aligny="bottom" align="left">keep</aspectratio><fadetime>300</fadetime><visible>!String.IsEmpty($VAR[HomeLogo])</visible></control>
  <control type="label"><left>0</left><top>50</top><width>660</width><height>200</height><font>f_h1</font><textcolor>white</textcolor><wrapmultiline>true</wrapmultiline><aligny>center</aligny><label>$VAR[HomeTitle]</label><visible>String.IsEmpty($VAR[HomeLogo])</visible></control>
  <control type="grouplist"><left>0</left><top>262</top><width>650</width><height>44</height><orientation>horizontal</orientation><itemgap>18</itemgap><usecontrolcoords>true</usecontrolcoords>
   {RATING('$VAR[HomeRating]', '!String.IsEmpty($VAR[HomeRating])', h=44)}
   <control type="label"><width>auto</width><height>44</height><font>f_tag</font><textcolor>text</textcolor><label>$VAR[HomeYear]</label></control>
   <control type="label"><width>auto</width><height>44</height><font>f_tag</font><textcolor>muted</textcolor><label>$VAR[HomeMpaa]</label><visible>!String.IsEmpty($VAR[HomeMpaa])</visible></control>
   <control type="label"><width>auto</width><height>44</height><font>f_tag</font><textcolor>muted</textcolor><label>$VAR[HomeDuration]</label><visible>!String.IsEmpty($VAR[HomeDuration])</visible></control>
  </control>
  {tbox('$VAR[HomePlot]', 0, 320, 630, 104, font='f_body', color='FFCFCBC4', vis=ROW_UP_HERO)}
  {tbox('$VAR[HomePlot]', 0, 320, 630, 90, font='f_small', color='muted', vis=f'![{ROW_UP_HERO}]')}
  <control type="grouplist"><left>0</left><top>486</top><width>900</width><height>60</height><orientation>horizontal</orientation><itemgap>14</itemgap><usecontrolcoords>true</usecontrolcoords>
   <visible>Control.HasFocus({SPOT})</visible><animation effect="fade" time="300">VisibleChange</animation>
   <control type="group"><width>210</width><height>60</height>{img('common/pill.png', w=210, h=60, color='white')}{img('icons/play.png', l=26, t=16, w=28, h=28, color='FF0A0A0A')}{lbl('Play', l=66, w=130, h=60, font='f_bodyB', color='FF0A0A0A')}</control>
   <control type="group"><width>250</width><height>60</height>{img('common/pill.png', w=250, h=60, color='glass2')}{img('icons/info.png', l=26, t=16, w=28, h=28)}{lbl('More Info', l=66, w=180, h=60, font='f_bodyB')}</control>
   <control type="label"><width>auto</width><height>60</height><font>f_tiny</font><textcolor>dim</textcolor><label>OK  info   ·   left / right  browse</label></control>
  </control>
 </control>
</control>

<!-- spotlight (dots double as the selector) -->
<control type="list" id="{SPOT}"><left>90</left><top>812</top><width>480</width><height>30</height><orientation>horizontal</orientation>
 <onup>9000</onup><ondown>5900</ondown><onclick>Action(Info)</onclick>
 <autoscroll time="11000">!Control.HasFocus({SPOT}) | true</autoscroll>
 <animation effect="fade" end="0" time="300" condition="![{ROW_UP_HERO}]">Conditional</animation>
 <itemlayout width="44" height="30">{img('common/white.png', l=6, t=14, w=34, h=3, color='40FFFFFF')}</itemlayout>
 <focusedlayout width="44" height="30">{img('common/white.png', l=6, t=13, w=34, h=5, color='accent', vis=f'Control.HasFocus({SPOT})')}{img('common/white.png', l=6, t=14, w=34, h=3, color='text', vis=f'!Control.HasFocus({SPOT})')}</focusedlayout>
 <content target="videos" limit="8">$VAR[SpotlightPath]</content>
</control>

<!-- rows -->
<control type="grouplist" id="5900"><left>0</left><top>560</top><width>1920</width><height>540</height><orientation>vertical</orientation><itemgap>4</itemgap><usecontrolcoords>true</usecontrolcoords>
 <animation effect="slide" start="0,0" end="0,330" time="500" tween="cubic" easing="out" condition="{ROW_UP_HERO}">Conditional</animation>
 <animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="600" delay="500"/><effect type="slide" start="0,120" end="0,0" time="800" delay="400" tween="cubic" easing="out"/></animation>
 <onup condition="Integer.IsGreater(Container({SPOT}).NumItems,0)">{SPOT}</onup><onup condition="!Integer.IsGreater(Container({SPOT}).NumItems,0)">9000</onup>
 {home_rows}
</control>

{SETUP_HOME}
<!-- top bar -->
<control type="group"><animation effect="slide" start="0,-80" end="0,0" time="600" tween="cubic" easing="out">WindowOpen</animation>
 {img('common/grad-up.png', h=150, color='990A0A0A')}
 {LOGO(70, 37)}
 <control type="grouplist" id="9000"><left>290</left><top>26</top><width>1100</width><height>70</height><orientation>horizontal</orientation><itemgap>8</itemgap>
  <onright>9100</onright><ondown condition="$EXP[EmptyLibrary]">7001</ondown><ondown condition="!$EXP[EmptyLibrary] + Integer.IsGreater(Container({SPOT}).NumItems,0)">{SPOT}</ondown><ondown condition="!$EXP[EmptyLibrary] + !Integer.IsGreater(Container({SPOT}).NumItems,0)">5900</ondown>
  <control type="button" id="9008"><width>auto</width><height>70</height><font>f_menu</font><label>● Playing</label><textoffsetx>14</textoffsetx><textcolor>accent</textcolor><focusedcolor>white</focusedcolor>
   <texturefocus border="8,0,8,10" colordiffuse="accent">common/underline.png</texturefocus><texturenofocus/>{RESUME_PLAYER}<visible>Player.HasMedia + !Skin.HasSetting(hidemenu_nowplaying)</visible></control>
  {menu_btns}
 </control>
 <control type="group" id="9100"><left>1468</left><top>30</top><width>212</width><height>64</height><defaultcontrol always="true">9101</defaultcontrol>
  <control type="button" id="9101"><left>0</left><top>0</top><width>64</width><height>64</height><label/><texturefocus colordiffuse="accent">common/circle.png</texturefocus><texturenofocus/><onleft>9000</onleft><onright>9102</onright><ondown condition="$EXP[EmptyLibrary]">7001</ondown><ondown condition="!$EXP[EmptyLibrary] + Integer.IsGreater(Container(5000).NumItems,0)">5000</ondown><ondown condition="!$EXP[EmptyLibrary] + !Integer.IsGreater(Container(5000).NumItems,0)">5900</ondown><onclick>VideoLibrary.Search</onclick></control><control type="image"><left>16</left><top>16</top><width>32</width><height>32</height><texture colordiffuse="text">icons/search.png</texture><visible>!Control.HasFocus(9101)</visible></control><control type="image"><left>16</left><top>16</top><width>32</width><height>32</height><texture colordiffuse="onfocus">icons/search.png</texture><visible>Control.HasFocus(9101)</visible></control>
  <control type="button" id="9102"><left>74</left><top>0</top><width>64</width><height>64</height><label/><texturefocus colordiffuse="accent">common/circle.png</texturefocus><texturenofocus/><onleft>9101</onleft><onright>9103</onright><ondown condition="$EXP[EmptyLibrary]">7001</ondown><ondown condition="!$EXP[EmptyLibrary] + Integer.IsGreater(Container(5000).NumItems,0)">5000</ondown><ondown condition="!$EXP[EmptyLibrary] + !Integer.IsGreater(Container(5000).NumItems,0)">5900</ondown><onclick>ActivateWindow(Settings)</onclick></control><control type="image"><left>90</left><top>16</top><width>32</width><height>32</height><texture colordiffuse="text">icons/settings.png</texture><visible>!Control.HasFocus(9102)</visible></control><control type="image"><left>90</left><top>16</top><width>32</width><height>32</height><texture colordiffuse="onfocus">icons/settings.png</texture><visible>Control.HasFocus(9102)</visible></control>
  <control type="button" id="9103"><left>148</left><top>0</top><width>64</width><height>64</height><label/><texturefocus colordiffuse="accent">common/circle.png</texturefocus><texturenofocus/><onleft>9102</onleft><ondown condition="$EXP[EmptyLibrary]">7001</ondown><ondown condition="!$EXP[EmptyLibrary] + Integer.IsGreater(Container(5000).NumItems,0)">5000</ondown><ondown condition="!$EXP[EmptyLibrary] + !Integer.IsGreater(Container(5000).NumItems,0)">5900</ondown><onclick>ActivateWindow(ShutdownMenu)</onclick></control><control type="image"><left>164</left><top>16</top><width>32</width><height>32</height><texture colordiffuse="text">icons/power.png</texture><visible>!Control.HasFocus(9103)</visible></control><control type="image"><left>164</left><top>16</top><width>32</width><height>32</height><texture colordiffuse="onfocus">icons/power.png</texture><visible>Control.HasFocus(9103)</visible></control>
 </control>
 <control type="group"><right>70</right><top>34</top><width>420</width><height>60</height>
  {lbl('$INFO[System.Time]', l=0, t=4, w=420, h=40, font='f_clock', align='right')}
  {lbl('$INFO[System.Date(DDD d MMM)]', l=0, t=42, w=420, h=30, font='f_tiny', color='muted', align='right')}
 </control>
</control>
<include>NowPlayingPill</include>
''', extra=f'<defaultcontrol always="true">9000</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor><onload condition="Integer.IsGreater(Container({SPOT}).NumItems,0)">SetFocus({SPOT})</onload>' + FIRSTRUN))

# --------------------------------------------------------------------------------------------
# library views
INFO_AREA_VIS = 'Control.IsVisible(50) | Control.IsVisible(53) | Control.IsVisible(54)'
def info_area():
    return f'''<control type="group"><left>96</left><top>140</top>
 <visible>{INFO_AREA_VIS}</visible>{VISFADE}{RISE(150)}
 {img('common/circle.png', l=0, t=11, w=11, h=11, color='accent')}
 {lbl('$VAR[ListKicker]', l=24, t=0, w=1300, h=34, font='f_tag', color='accent3')}
 <control type="image"><left>0</left><top>44</top><width>560</width><height>120</height><texture>$VAR[ListLogo]</texture><aspectratio aligny="bottom" align="left">keep</aspectratio><fadetime>250</fadetime><visible>!String.IsEmpty($VAR[ListLogo])</visible></control>
 <control type="label"><left>0</left><top>44</top><width>650</width><height>120</height><font>f_h1s</font><textcolor>white</textcolor><aligny>bottom</aligny><label>$VAR[ListTitle]</label><visible>String.IsEmpty($VAR[ListLogo])</visible></control>
 <control type="grouplist"><left>0</left><top>176</top><width>650</width><height>40</height><orientation>horizontal</orientation><itemgap>20</itemgap><usecontrolcoords>true</usecontrolcoords>
  {RATING('$INFO[ListItem.Rating]', '!String.IsEmpty(ListItem.Rating)', h=40)}
  <control type="label"><width>auto</width><height>40</height><font>f_body</font><label>$INFO[ListItem.Year]</label></control>
  <control type="label"><width>auto</width><height>40</height><font>f_small</font><label>$INFO[ListItem.MPAA]</label></control>
  <control type="label"><width>auto</width><height>40</height><font>f_body</font><textcolor>muted</textcolor><label>$INFO[ListItem.Duration]</label></control>
  <control type="label"><width>auto</width><height>40</height><font>f_body</font><textcolor>muted</textcolor><label>$INFO[ListItem.Property(TotalSeasons),, seasons]$INFO[ListItem.Property(TotalEpisodes), · , episodes]</label><visible>String.IsEqual(ListItem.DBType,tvshow)</visible></control>
  <control type="label"><width>auto</width><height>40</height><font>f_body</font><textcolor>muted</textcolor><label>$INFO[ListItem.Property(Album_Duration)]$INFO[ListItem.Property(Album_Label), · ]</label><visible>String.IsEqual(ListItem.DBType,album)</visible></control>
 </control>
 {tbox('$VAR[ListPlot]', 0, 224, 630, 96, font='f_small', color='muted')}
</control>'''

LIB_TOP = 470
def view_poster(cid=50, content_vis='Container.Content(movies) | Container.Content(tvshows) | Container.Content(sets) | Container.Content(seasons)'):
    return f'''<control type="panel" id="{cid}"><left>70</left><top>{LIB_TOP - 20}</top><width>1812</width><height>{1080 - LIB_TOP + 20}</height><orientation>vertical</orientation>
 <onleft>9050</onleft><onup>9050</onup><pagecontrol>60</pagecontrol><scrolltime tween="cubic" easing="out">380</scrolltime><preloaditems>2</preloaditems>
 <viewtype label="Posters">list</viewtype><visible>{content_vis}</visible>{RISE(250)}
 {poster_layout(cid, w=196, h=294, pad_l=13, pad_t=30, caption=False, item_w=222, item_h=364)}
</control>'''

def view_square(cid=53):
    return f'''<control type="panel" id="{cid}"><left>70</left><top>{LIB_TOP - 20}</top><width>1812</width><height>{1080 - LIB_TOP + 20}</height><orientation>vertical</orientation>
 <onleft>9050</onleft><onup>9050</onup><pagecontrol>60</pagecontrol><preloaditems>2</preloaditems>
 <viewtype label="Squares">list</viewtype><visible>Container.Content(albums) | Container.Content(artists)</visible>{RISE(250)}
 {square_layout(cid, w=196, pad_l=13, pad_t=30)}
</control>'''

def view_wide(cid=54):
    return f'''<control type="panel" id="{cid}"><left>70</left><top>{LIB_TOP - 20}</top><width>1812</width><height>{1080 - LIB_TOP + 20}</height><orientation>vertical</orientation>
 <onleft>9050</onleft><onup>9050</onup><pagecontrol>60</pagecontrol><preloaditems>2</preloaditems>
 <viewtype label="Landscape">list</viewtype><visible>Container.Content(musicvideos) | Container.Content(movies) | Container.Content(episodes)</visible>{RISE(250)}
 {wide_layout(cid, w=410, h=231, pad_l=17, pad_t=30)}
</control>'''

def view_episodes(cid=51):
    W = 1500
    def lay(focus):
        bg = (f'<control type="image"><left>0</left><top>8</top><width>{W}</width><height>196</height><texture border="24" colordiffuse="accentsoft">common/rr24.png</texture></control>' + img('common/white.png', l=0, t=28, w=5, h=156, color='accent')) if focus else ''
        anim = '<animation effect="slide" start="0,0" end="14,0" time="300" tween="cubic" easing="out">Focus</animation>' if focus else ''
        return f'''{bg}<control type="group">{anim}
 {lbl('$INFO[ListItem.Episode]', l=20, t=8, w=60, h=196, font='f_h2', color='dim', align='center')}
 <control type="image"><left>100</left><top>22</top><width>300</width><height>168</height><texture border="16" colordiffuse="panel2">common/rr16.png</texture></control>
 <control type="image"><left>100</left><top>22</top><width>300</width><height>168</height><texture diffuse="masks/wide.png" background="true">$VAR[WideArt]</texture><aspectratio>scale</aspectratio></control>
 <control type="progress"><left>116</left><top>176</top><width>268</width><height>4</height><info>ListItem.PercentPlayed</info><visible>Integer.IsGreater(ListItem.PercentPlayed,0)</visible></control>
 {img('common/circle.png', l=232, t=88, w=36, h=36, color='CC000000', vis='false') if not focus else img('icons/play.png', l=232, t=88, w=36, h=36)}
 {lbl('$INFO[ListItem.Title]', l=430, t=30, w=880, h=44, font='f_title', color='white' if focus else 'text')}
 {lbl('$INFO[ListItem.Duration]$INFO[ListItem.Premiered, · ]', l=1100, t=30, w=380, h=44, font='f_small', color='dim', align='right')}
 {img('icons/check.png', l=1440, t=38, w=28, h=28, color='green', vis='Integer.IsGreater(ListItem.PlayCount,0)')}
 {tbox('$INFO[ListItem.Plot]', 430, 82, 1040, 100, font='f_small', color='muted')}
</control>'''
    return f'''<control type="list" id="{cid}"><left>96</left><top>200</top><width>{W}</width><height>870</height><orientation>vertical</orientation>
 <onleft>9050</onleft><onright>60</onright><pagecontrol>60</pagecontrol><preloaditems>2</preloaditems>
 <viewtype label="Episodes">list</viewtype><visible>Container.Content(episodes)</visible>{RISE(200)}
 <itemlayout width="{W}" height="212">{lay(False)}</itemlayout><focusedlayout width="{W}" height="212">{lay(True)}</focusedlayout>
</control>'''

def view_list(cid=52, music=False):
    W = 1060
    def lay(focus):
        return (f'''<control type="image"><left>0</left><top>4</top><width>{W}</width><height>76</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus({cid})</visible></control>
 <control type="image"><left>0</left><top>4</top><width>{W}</width><height>76</height><texture border="16" colordiffuse="accentsoft">common/rr16.png</texture><visible>!Control.HasFocus({cid})</visible></control>''' if focus else '') + f'''
 {lbl('$INFO[ListItem.TrackNumber]', l=10, t=4, w=50, h=76, font='f_mono', color='dim', align='center', vis='Container.Content(songs)')}
 <control type="image"><left>20</left><top>14</top><width>56</width><height>56</height><texture diffuse="masks/thumb.png" background="true">$INFO[ListItem.Icon]</texture><aspectratio>keep</aspectratio><visible>!Container.Content(songs)</visible></control>
 {lbl('$INFO[ListItem.Label]', l=96, t=4, w=W - 330, h=76, font='f_bodyM', color='white' if focus else 'text', scroll=focus)}
 {lbl('$INFO[ListItem.Label2]', l=W - 240, t=4, w=220, h=76, font='f_small', color='FFEDEAF5' if focus else 'dim', align='right')}
 {img('icons/check.png', l=W - 280, t=28, w=26, h=26, color='green', vis='Integer.IsGreater(ListItem.PlayCount,0) + !Container.Content(songs)')}'''
    return f'''<control type="list" id="{cid}"><left>96</left><top>190</top><width>{W}</width><height>860</height><orientation>vertical</orientation>
 <onleft>9050</onleft><onright>60</onright><pagecontrol>60</pagecontrol>
 <viewtype label="List">list</viewtype>{RISE(150)}
 <itemlayout width="{W}" height="84">{lay(False)}</itemlayout><focusedlayout width="{W}" height="84">{lay(True)}</focusedlayout>
</control>
<control type="group"><left>1250</left><top>190</top><visible>Control.IsVisible({cid})</visible>{RISE(300)}
 <control type="image"><left>0</left><top>0</top><width>560</width><height>560</height><texture border="24" colordiffuse="glass">common/rr24.png</texture></control>
 <control type="image"><left>20</left><top>20</top><width>520</width><height>520</height><texture background="true">$VAR[PosterArt]</texture><aspectratio>keep</aspectratio><fadetime>250</fadetime></control>
 {lbl('$INFO[ListItem.Label]', l=0, t=584, w=560, h=50, font='f_title', color='white', scroll=True)}
 {lbl('$INFO[ListItem.Artist]$INFO[ListItem.Album, · ]$INFO[ListItem.Year, · ]', l=0, t=634, w=560, h=36, font='f_small', color='muted')}
 {tbox('$VAR[ListPlot]', 0, 680, 560, 170, font='f_small', color='dim')}
</control>'''

def _now_card():
    f = 'Control.HasFocus(9049)'
    def txt(focused):
        v = f if focused else '!' + f
        return (lbl('Now playing', l=112, t=14, w=310, h=30, font='f_tag', color='onfocus' if focused else 'accent', vis=v)
                + lbl('$INFO[Player.Title]', l=112, t=42, w=310, h=40, font='f_bodyB', color='onfocus' if focused else 'white', scroll=focused, vis=v)
                + lbl('$INFO[Player.Time] / $INFO[Player.Duration]', l=112, t=80, w=310, h=26, font='f_tiny', color='onfocus' if focused else 'muted', vis=v))
    return (f'''<control type="group"><width>440</width><height>124</height><visible>Player.HasMedia</visible>
 <control type="button" id="9049"><left>0</left><top>0</top><width>440</width><height>116</height><label/>
  <texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass2">common/rr16.png</texturenofocus>{RESUME_PLAYER}</control>
 <control type="image"><left>16</left><top>18</top><width>80</width><height>80</height><texture diffuse="masks/thumb.png">$INFO[Player.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
 {txt(True)}{txt(False)}
 <control type="progress"><left>16</left><top>106</top><width>408</width><height>4</height><info>Player.Progress</info></control>
</control>''')
NOW_CARD = None

def side_menu(video=True):
    global NOW_CARD
    NOW_CARD = NOW_CARD or _now_card()
    btn = lambda cid, label, oc='', ic='settings': f'''<control type="button" id="{cid}"><width>440</width><height>72</height><label>{label}</label><textoffsetx>34</textoffsetx>{f'<onclick>{oc}</onclick>' if oc else ''}</control>'''
    items = [
        btn(9051, 'View: $INFO[Container.Viewmode]', 'Container.NextViewMode'),
        btn(3, ''), btn(4, 'Order: $INFO[Container.SortOrder]'),
    ]
    if video: items.append(btn(10, ''))
    items += [btn(19, '$LOCALIZE[587]'), btn(8, '$LOCALIZE[137]')]
    if not video: items.append(f'<control type="radiobutton" id="16"><width>440</width><height>72</height><label>$LOCALIZE[589]</label></control>')
    items.append(f'<control type="button" id="9059"><width>440</width><height>72</height><label>Update library</label><textoffsetx>34</textoffsetx><onclick>UpdateLibrary({"video" if video else "music"})</onclick></control>')
    icons = ['grid', 'sort', 'sort', 'eye', 'filter', 'search'] if video else ['grid', 'sort', 'sort', 'filter', 'search', 'party']
    return f'''<control type="group"><left>-520</left><top>0</top>
 <animation effect="slide" start="0,0" end="520,0" time="420" tween="cubic" easing="out" condition="[ControlGroup(9050).HasFocus | Control.HasFocus(9049)]">Conditional</animation>
 <control type="image"><left>0</left><top>0</top><width>520</width><height>1080</height><texture colordiffuse="panel">common/white.png</texture></control>
 {img('common/grad-right.png', l=520, w=120, color='99000000', vis='[ControlGroup(9050).HasFocus | Control.HasFocus(9049)]')}
 {lbl('Options', l=60, t=50, w=400, h=60, font='f_h2', color='white')}
 {lbl('$INFO[Container.NumItems] items', l=62, t=110, w=400, h=34, font='f_small', color='muted')}
 <control type="group"><left>40</left><top>170</top>{NOW_CARD}</control>
 <control type="grouplist" id="9050"><left>40</left><top>170</top><width>440</width><height>860</height><itemgap>8</itemgap><onup condition="Player.HasMedia">9049</onup>
  <animation effect="slide" start="0,0" end="0,132" time="0" condition="Player.HasMedia">Conditional</animation><onright condition="Control.IsVisible(50)">50</onright><onright condition="Control.IsVisible(51)">51</onright><onright condition="Control.IsVisible(52)">52</onright><onright condition="Control.IsVisible(53)">53</onright><onright condition="Control.IsVisible(54)">54</onright>
  {''.join(items)}
 </control>
</control>'''

def media_window(video=True):
    views = '50,53,51,54,52' if video else '53,52,50,54,51'
    return window(f'''
<include content="Backdrop"><param name="art" value="$VAR[ListFanart]"/><param name="ph" value="318"/><param name="show" value="$EXP[HasListFanart]"/></include>
<include content="TopBar"><param name="title" value="$INFO[Container.FolderName]"/><param name="sub" value="$INFO[Container.NumItems,, items]$INFO[Container.SortMethod, · sorted by ]$INFO[Container.Property(filter), · filter: ]"/></include>
{info_area()}
{view_poster()}{view_square()}{view_wide()}{view_episodes()}{view_list()}
<control type="scrollbar" id="60"><right>34</right><top>{LIB_TOP}</top><height>560</height><onleft condition="Control.IsVisible(50)">50</onleft><onleft condition="Control.IsVisible(51)">51</onleft><onleft condition="Control.IsVisible(52)">52</onleft><onleft condition="Control.IsVisible(53)">53</onleft><onleft condition="Control.IsVisible(54)">54</onleft><animation effect="fade" start="0" end="100" time="300">Focus</animation></control>
{lbl('Left for options', l=96, t=1036, w=300, h=30, font='f_tiny', color='dim')}
<include>NowPlayingPill</include>
{side_menu(video)}
''', extra=f'<defaultcontrol always="true">50</defaultcontrol><views>{views}</views><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade(400, 250))

put('MyVideoNav.xml', media_window(True))
put('MyMusicNav.xml', media_window(False))

put('MyPlaylist.xml', window(f'''
<include content="Backdrop"><param name="art" value="$VAR[ListFanart]"/><param name="ph" value="318"/><param name="show" value="$EXP[HasListFanart]"/></include>
<include content="TopBar"><param name="title" value="Playlist"/><param name="sub" value="$INFO[Container.NumItems,, items]"/></include>
{view_list(50)}
<control type="grouplist" id="9000"><left>96</left><top>1000</top><width>1100</width><height>64</height><orientation>horizontal</orientation><itemgap>12</itemgap><onup>50</onup>
 <control type="radiobutton" id="20"><width>auto</width><height>60</height><label>$LOCALIZE[191]</label></control>
 <control type="button" id="26"><width>auto</width><height>60</height><label/></control>
 <control type="button" id="21"><width>auto</width><height>60</height><label>$LOCALIZE[190]</label></control>
 <control type="button" id="22"><width>auto</width><height>60</height><label>$LOCALIZE[192]</label></control>
</control>''', extra='<defaultcontrol always="true">50</defaultcontrol><views>50</views>' + anim_fade()).replace('<onleft>9050</onleft>', '<ondown>9000</ondown>').replace('<top>190</top><width>1060</width><height>860</height>', '<top>190</top><width>1060</width><height>790</height>'))

put('MyFavourites.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[1036]"/></include>
{view_list(50)}''', extra='<defaultcontrol always="true">50</defaultcontrol><views>50</views>' + anim_fade()).replace('<onleft>9050</onleft>', ''))

# --------------------------------------------------------------------------------------------
# INFO DIALOGS
def info_btn(cid, label, icon, vis=None, primary=False):
    v = f'<visible>{vis}</visible>' if vis else ''
    if primary:
        return f'''<control type="button" id="{cid}"><width>auto</width><height>72</height><label>{label}</label><font>f_bodyB</font><textoffsetx>70</textoffsetx><textcolor>FF0A0A0A</textcolor><focusedcolor>FF0A0A0A</focusedcolor>
<texturefocus border="32" colordiffuse="white">common/pill.png</texturefocus><texturenofocus border="32" colordiffuse="E6FFFFFF">common/pill.png</texturenofocus>{v}</control>'''
    return f'''<control type="button" id="{cid}"><width>auto</width><height>72</height><label>{label}</label><font>f_bodyM</font><textoffsetx>40</textoffsetx>
<texturefocus border="32" colordiffuse="accent">common/pill.png</texturefocus><texturenofocus border="32" colordiffuse="3DFFFFFF">common/pill.png</texturenofocus>{v}</control>'''

put('DialogVideoInfo.xml', window(f'''
<include content="Backdrop"><param name="art" value="$VAR[ListFanart]"/><param name="ph" value="700"/><param name="show" value="$EXP[HasListFanart]"/></include>
<control type="group"><left>110</left><top>120</top>
 <animation type="WindowOpen"><effect type="fade" start="0" end="100" time="600" delay="150"/><effect type="slide" start="-70,0" end="0,0" time="800" delay="150" tween="cubic" easing="out"/></animation>
 {img('common/circle.png', l=0, t=11, w=11, h=11, color='accent')}
 {lbl('$VAR[ListKicker]', l=24, t=0, w=1100, h=34, font='f_tag', color='accent3')}
 <control type="image"><left>0</left><top>48</top><width>600</width><height>190</height><texture>$VAR[ListLogo]</texture><aspectratio aligny="bottom" align="left">keep</aspectratio><visible>!String.IsEmpty($VAR[ListLogo])</visible></control>
 <control type="label"><left>0</left><top>44</top><width>640</width><height>200</height><font>f_h1</font><textcolor>white</textcolor><wrapmultiline>true</wrapmultiline><aligny>center</aligny><label>$VAR[ListTitle]</label><visible>String.IsEmpty($VAR[ListLogo])</visible></control>
 {lbl('$INFO[ListItem.Tagline]', l=0, t=252, w=620, h=40, font='f_bodyM', color='muted', vis='!String.IsEmpty(ListItem.Tagline)')}
 <control type="grouplist"><left>0</left><top>300</top><width>640</width><height>44</height><orientation>horizontal</orientation><itemgap>18</itemgap><usecontrolcoords>true</usecontrolcoords>
  {RATING('$INFO[ListItem.Rating]', '!String.IsEmpty(ListItem.Rating)', h=44)}
  <control type="label"><width>auto</width><height>44</height><label>$INFO[ListItem.Year]</label></control>
  <control type="label"><width>auto</width><height>44</height><font>f_small</font><label>$INFO[ListItem.MPAA]</label></control>
  <control type="label"><width>auto</width><height>44</height><textcolor>muted</textcolor><label>$INFO[ListItem.Duration]</label></control>
  <control type="label"><width>auto</width><height>44</height><textcolor>muted</textcolor><label>$INFO[ListItem.Property(TotalSeasons),, seasons]$INFO[ListItem.Property(TotalEpisodes), · , episodes]$INFO[ListItem.Property(WatchedEpisodes), · , watched]</label><visible>String.IsEqual(ListItem.DBType,tvshow)</visible></control>
  <control type="label"><width>auto</width><height>44</height><textcolor>green</textcolor><label>Watched</label><visible>Integer.IsGreater(ListItem.PlayCount,0)</visible></control>
 </control>
 {lbl('$INFO[ListItem.Genre]', l=0, t=350, w=620, h=36, font='f_tag', color='muted')}
 {tbox('$INFO[ListItem.Plot]', 0, 400, 610, 160, font='f_small', color='FFCFCBC4', auto=True)}
 {lbl('$INFO[ListItem.Director,Director  ]$INFO[ListItem.Studio,   ·   ]', l=0, t=570, w=620, h=34, font='f_tiny', color='dim')}
 <control type="grouplist" id="9000"><left>0</left><top>620</top><width>1500</width><height>80</height><orientation>horizontal</orientation><itemgap>16</itemgap><ondown>50</ondown>
  {info_btn(8, '$VAR[PlayLabel]', 'play', primary=True)}
  {info_btn(11, '$LOCALIZE[20410]', 'film', vis='!String.IsEmpty(ListItem.Trailer)')}
  {info_btn(6, '$LOCALIZE[184]', 'refresh', vis='Control.IsEnabled(6)')}
  {info_btn(10, 'Artwork', 'edit')}
 </control>
 {img('icons/play.png', l=26, t=641, w=30, h=30, color='FF0A0A0A')}
 {lbl('$INFO[ListItem.PercentPlayed,,% watched]', l=0, t=706, w=600, h=30, font='f_tiny', color='muted', vis='Integer.IsGreater(ListItem.PercentPlayed,0)')}
</control>
<!-- poster / still -->
<control type="group"><right>110</right><top>140</top><width>420</width><height>630</height>
 <animation type="WindowOpen"><effect type="fade" start="0" end="100" time="700" delay="300"/><effect type="zoom" start="85" end="100" center="auto" time="900" delay="300" tween="back" easing="out"/></animation>
 <visible>false</visible>
 <control type="image"><left>-48</left><top>-48</top><width>516</width><height>726</height><texture border="70" colordiffuse="99000000">frames/shadow.png</texture></control>
 <control type="image"><left>0</left><top>0</top><width>420</width><height>630</height><texture diffuse="masks/big.png" background="true">$VAR[PosterArt]</texture><aspectratio>scale</aspectratio></control>
</control>
<control type="group"><right>110</right><top>200</top><width>560</width><height>315</height><visible>false</visible>
 <control type="image"><left>-48</left><top>-48</top><width>656</width><height>411</height><texture border="70" colordiffuse="99000000">frames/shadow.png</texture></control>
 <control type="image"><left>0</left><top>0</top><width>560</width><height>315</height><texture diffuse="masks/wide.png" background="true">$INFO[ListItem.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
</control>
<!-- cast -->
{lbl('Cast', l=110, t=852, w=600, h=40, font='f_row', vis='Integer.IsGreater(Container(50).NumItems,0)')}
<control type="panel" id="50"><left>96</left><top>896</top><width>1730</width><height>184</height><orientation>horizontal</orientation><onup>9000</onup>
 <animation type="WindowOpen"><effect type="fade" start="0" end="100" time="600" delay="500"/><effect type="slide" start="0,60" end="0,0" time="700" delay="500" tween="cubic" easing="out"/></animation>
 <itemlayout width="200" height="190"><control type="image"><left>48</left><top>6</top><width>104</width><height>104</height><texture colordiffuse="panel2">common/circle.png</texture></control>
  <control type="image"><left>48</left><top>6</top><width>104</width><height>104</height><texture diffuse="masks/circle.png" background="true">$INFO[ListItem.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
  {lbl('$INFO[ListItem.Label]', l=0, t=116, w=200, h=32, font='f_smallM', align='center')}{lbl('$INFO[ListItem.Label2]', l=0, t=146, w=200, h=28, font='f_tiny', color='dim', align='center')}</itemlayout>
 <focusedlayout width="200" height="190"><control type="image"><left>12</left><top>-30</top><width>176</width><height>176</height><texture colordiffuse="focus">frames/glow-round.png</texture><visible>Control.HasFocus(50)</visible></control>
  <control type="image"><left>48</left><top>6</top><width>104</width><height>104</height><texture colordiffuse="panel2">common/circle.png</texture></control>
  <control type="image"><left>48</left><top>6</top><width>104</width><height>104</height><texture diffuse="masks/circle.png" background="true">$INFO[ListItem.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
  {lbl('$INFO[ListItem.Label]', l=0, t=116, w=200, h=32, font='f_smallM', color='white', align='center', scroll=True)}{lbl('$INFO[ListItem.Label2]', l=0, t=146, w=200, h=28, font='f_tiny', color='muted', align='center')}</focusedlayout>
</control>''', extra='<defaultcontrol always="true">8</defaultcontrol>' + anim_fade(400, 250), type_='dialog'))

put('DialogMusicInfo.xml', window(f'''
{img('common/white.png', color='bg')}
<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><texture background="true">$VAR[ListFanart]</texture><aspectratio>scale</aspectratio><colordiffuse>99FFFFFF</colordiffuse></control>
<control type="image"><left>-200</left><top>-200</top><width>2320</width><height>1480</height><texture background="true" colordiffuse="59FFFFFF">$INFO[ListItem.Art(thumb)]</texture><aspectratio>scale</aspectratio><visible>String.IsEmpty($VAR[ListFanart])</visible>
 <animation effect="rotate" end="6" center="auto" time="20000" tween="sine" pulse="true" condition="true">Conditional</animation></control>
{img('common/white.png', color='E60A0A0A')}
<control type="group"><left>110</left><top>130</top>{RISE(100)}
 <control type="image"><left>-48</left><top>-48</top><width>516</width><height>516</height><texture border="70" colordiffuse="99000000">frames/shadow.png</texture></control>
 <control type="image"><left>0</left><top>0</top><width>420</width><height>420</height><texture diffuse="masks/square.png" background="true">$INFO[ListItem.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
 {img('common/circle.png', l=0, t=476, w=11, h=11, color='accent')}
 {lbl('$INFO[ListItem.DBType]', l=24, t=465, w=600, h=34, font='f_tag', color='accent3')}
 <control type="label"><left>0</left><top>505</top><width>900</width><height>160</height><font>f_h1</font><textcolor>white</textcolor><wrapmultiline>true</wrapmultiline><aligny>top</aligny><label>$INFO[ListItem.Label]</label></control>
 {lbl('$INFO[ListItem.Artist]$INFO[ListItem.Year, · ]$INFO[ListItem.Genre, · ]', l=0, t=670, w=900, h=40, font='f_body', color='muted')}
 <control type="grouplist" id="9000"><left>0</left><top>740</top><width>900</width><height>80</height><orientation>horizontal</orientation><itemgap>16</itemgap><onright>50</onright>
  {info_btn(8, '$LOCALIZE[208]', 'play', primary=True)}{info_btn(6, '$LOCALIZE[184]', 'refresh')}{info_btn(10, 'Artwork', 'edit')}
 </control>
 {img('icons/play.png', l=26, t=762, w=30, h=30, color='FF0A0A0A')}
 {tbox('$VAR[ListPlot]', 0, 850, 900, 120, font='f_small', color='muted', auto=True)}
</control>
<control type="list" id="50"><left>1080</left><top>130</top><width>740</width><height>860</height><onleft>9000</onleft>{RISE(300)}
 <itemlayout width="740" height="76">{lbl('$INFO[ListItem.TrackNumber]', l=0, t=0, w=60, h=76, font='f_mono', color='dim', align='center')}{lbl('$INFO[ListItem.Label]', l=70, t=0, w=520, h=76, font='f_bodyM')}{lbl('$INFO[ListItem.Label2]', l=590, t=0, w=130, h=76, font='f_small', color='dim', align='right')}</itemlayout>
 <focusedlayout width="740" height="76"><control type="image"><width>740</width><height>76</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus(50)</visible></control>
  {lbl('$INFO[ListItem.TrackNumber]', l=0, t=0, w=60, h=76, font='f_mono', color='white', align='center')}{lbl('$INFO[ListItem.Label]', l=70, t=0, w=520, h=76, font='f_bodyB', color='white', scroll=True)}{lbl('$INFO[ListItem.Label2]', l=590, t=0, w=130, h=76, font='f_small', color='white', align='right')}</focusedlayout>
</control>''', extra='<defaultcontrol always="true">9000</defaultcontrol>' + anim_fade(400, 250), type_='dialog'))

# --------------------------------------------------------------------------------------------
# PLAYER
PROG_BAR = lambda t, w=1720, l=100: f'''<control type="group"><left>{l}</left><top>{t}</top>
 <control type="progress"><left>0</left><top>0</top><width>{w}</width><height>8</height><info>Player.ProgressCache</info><texturebg border="3" colordiffuse="26FFFFFF">common/rr8.png</texturebg><midtexture border="3" colordiffuse="40FFFFFF">common/rr8.png</midtexture></control>
 <control type="progress"><left>0</left><top>0</top><width>{w}</width><height>8</height><info>Player.Progress</info><texturebg>common/clear.png</texturebg><midtexture border="3" colordiffuse="accent">common/rr8.png</midtexture></control>
</control>'''

TIMES = lambda t: f'''{lbl('$INFO[Player.Time]', l=100, t=t, w=400, h=40, font='f_mono', color='text')}
{lbl('$INFO[Player.TimeRemaining,-,]   ·   Ends $INFO[Player.FinishTime]', l=1020, t=t, w=800, h=40, font='f_mono', color='muted', align='right')}'''

put('DialogSeekBar.xml', window(f'''
<control type="group"><visible>![Window.IsVisible(videoosd) | Window.IsVisible(musicosd) | Window.IsVisible(fullscreeninfo)] + [Player.Seeking | Player.HasPerformedSeek(3) | Player.Paused | Player.Forwarding | Player.Rewinding | Player.Caching] + !Window.IsVisible(visualisation)</visible>
 <animation effect="fade" time="250">VisibleChange</animation>
 {img('common/grad-down.png', t=700, h=380, color='F2000000')}
 {lbl('$VAR[VideoTitle]', l=100, t=890, w=1300, h=60, font='f_h2', color='white')}
 {lbl('$VAR[VideoSub]', l=100, t=946, w=1300, h=36, font='f_bodyM', color='muted')}
 {lbl('$INFO[Player.SeekStepSize]', l=1420, t=900, w=400, h=50, font='f_osd', color='accent3', align='right', vis='Player.Seeking | Player.HasPerformedSeek(3)')}
 {lbl('Paused', l=1420, t=900, w=400, h=50, font='f_osd', color='white', align='right', vis='Player.Paused + !Player.Seeking')}
 {lbl('Buffering $INFO[Player.CacheLevel]%', l=1420, t=900, w=400, h=50, font='f_bodyM', color='accent3', align='right', vis='Player.Caching')}
 {PROG_BAR(1000)}{TIMES(1018)}
</control>''', extra='<depth>DepthOSD</depth>', type_='dialog'))

put('VideoFullScreen.xml', window(f'''
<!-- pause screen: "You're watching" -->
<control type="group"><visible>Player.Paused + !Player.Seeking + !Window.IsVisible(videoosd) + !Window.IsVisible(fullscreeninfo)</visible>
 <animation effect="fade" start="0" end="100" time="900" delay="4000">Visible</animation><animation effect="fade" start="100" end="0" time="250">Hidden</animation>
 {img('common/grad-left.png', w=1600, color='F2000000')}
 {img('common/grad-down.png', t=500, h=580, color='CC000000')}
 <control type="group"><left>100</left><top>260</top>
  <animation effect="slide" start="-80,0" end="0,0" time="900" delay="4000" tween="cubic" easing="out">Visible</animation>
  {lbl("You're watching", l=0, t=0, w=800, h=40, font='f_tag', color='accent3')}
  <control type="image"><left>0</left><top>50</top><width>700</width><height>180</height><texture>$VAR[VideoLogo]</texture><aspectratio aligny="bottom" align="left">keep</aspectratio><visible>!String.IsEmpty($VAR[VideoLogo])</visible></control>
  <control type="label"><left>0</left><top>40</top><width>1200</width><height>200</height><font>f_hero</font><textcolor>white</textcolor><wrapmultiline>true</wrapmultiline><aligny>bottom</aligny><label>$VAR[VideoTitle]</label><visible>String.IsEmpty($VAR[VideoLogo])</visible></control>
  {lbl('$VAR[VideoSub]', l=0, t=250, w=1200, h=46, font='f_title', color='text')}
  {tbox('$INFO[VideoPlayer.Plot]', 0, 310, 1000, 170, font='f_body', color='FFCFCBC4')}
 </control>
</control>
<!-- up next -->
<control type="group"><right>90</right><bottom>160</bottom><width>620</width><height>150</height>
 <visible>VideoPlayer.Content(episodes) + !String.IsEmpty(VideoPlayer.NextTitle) + Integer.IsGreater(Player.Progress,95) + !Window.IsVisible(videoosd) + !Player.Paused</visible>
 <animation effect="slide" start="700,0" end="0,0" time="600" tween="back" easing="out">Visible</animation><animation effect="slide" start="0,0" end="700,0" time="300">Hidden</animation>
 <control type="image"><left>-48</left><top>-48</top><width>716</width><height>246</height><texture border="70" colordiffuse="99000000">frames/shadow.png</texture></control>
 <control type="image"><width>620</width><height>150</height><texture border="24" colordiffuse="panel">common/rr24.png</texture></control>
 {lbl('Up next', l=30, t=20, w=560, h=30, font='f_tag', color='accent3')}
 {lbl('$INFO[VideoPlayer.NextTitle]', l=30, t=52, w=560, h=46, font='f_title', color='white', scroll=True)}
 {lbl('Starts in $INFO[Player.TimeRemaining(ss)]s', l=30, t=98, w=560, h=34, font='f_small', color='muted')}
</control>
''', extra='', type_=None))

put('DialogFullScreenInfo.xml', window(f'''
{img('common/grad-up.png', h=420, color='F2000000')}
{img('common/grad-down.png', t=700, h=380, color='F2000000')}
<control type="group"><left>100</left><top>60</top>{RISE()}
 <control type="image"><left>0</left><top>0</top><width>180</width><height>270</height><texture diffuse="masks/poster.png">$INFO[Player.Art(poster)]</texture><aspectratio>scale</aspectratio><visible>!String.IsEmpty(Player.Art(poster))</visible></control>
 <control type="group"><left>220</left><top>20</top>
  {lbl('$VAR[VideoTitle]', l=0, t=0, w=1100, h=70, font='f_h2', color='white')}
  {lbl('$VAR[VideoSub]', l=0, t=70, w=1100, h=40, font='f_bodyM', color='muted')}
  {tbox('$INFO[VideoPlayer.Plot]', 0, 124, 1100, 130, font='f_small', color='muted')}
 </control>
</control>
<include>Clock</include>
{PROG_BAR(1000)}{TIMES(1018)}
''', extra='<depth>DepthOSD</depth>' + anim_fade(), type_='dialog'))

def osd_btn(cid, icon, label, oc, vis=None, big=False):
    s = 96 if big else 76
    i = 44 if big else 34
    v = f'<visible>{vis}</visible>' if vis else ''
    return f'''<control type="button" id="{cid}"><width>{s}</width><height>{s}</height><label>{label}</label><textcolor>invisible</textcolor><focusedcolor>invisible</focusedcolor>
<texturefocus colordiffuse="accent">common/circle.png</texturefocus><texturenofocus colordiffuse="{"E6FFFFFF" if big else "1AFFFFFF"}">common/circle.png</texturenofocus>
<onclick>{oc}</onclick>{v}</control>'''

def osd_icons(defs):
    """icon overlay grouplist matching a buttons grouplist (same geometry)"""
    out = ''
    for (cid, icon, label, oc, vis, big) in defs:
        s = 96 if big else 76; i = 44 if big else 34
        v = f'<visible>{vis}</visible>' if vis else ''
        col = 'FF0A0A0A' if big else 'white'
        out += f'<control type="group"><width>{s}</width><height>{s}</height>{v}{img("icons/" + icon + ".png", l=(s - i) // 2, t=(s - i) // 2, w=i, h=i, color=col)}{img("icons/" + icon + ".png", l=(s - i) // 2, t=(s - i) // 2, w=i, h=i, color="white", vis=f"Control.HasFocus({cid})") if big else ""}</control>'
    return out

VOSD = [
    (601, 'prev', 'Previous', 'PlayerControl(Previous)', None, False),
    (602, 'rew', 'Back 10 s', 'Seek(-10)', None, False),
    (603, 'pause', 'Pause', 'PlayerControl(Play)', '!Player.Paused', True),
    (604, 'play', 'Play', 'PlayerControl(Play)', 'Player.Paused', True),
    (605, 'fwd', 'Forward 10 s', 'Seek(10)', None, False),
    (606, 'next', 'Next', 'PlayerControl(Next)', None, False),
    (607, 'stop', 'Stop', 'PlayerControl(Stop)', None, False),
]
VOSD2 = [
    (611, 'subs', 'Subtitles', 'ActivateWindow(osdsubtitlesettings)', None, False),
    (612, 'audio', 'Audio', 'ActivateWindow(osdaudiosettings)', None, False),
    (613, 'video', 'Video settings', 'ActivateWindow(osdvideosettings)', None, False),
    (614, 'bookmark', 'Bookmarks', 'ActivateWindow(videobookmarks)', None, False),
    (615, 'info', 'Codec info', 'ActivateWindow(playerprocessinfo)', None, False),
]
def osd_group(gid, defs, align, left, width, up, down):
    btns = ''.join(osd_btn(*d) for d in defs)
    return f'''<control type="grouplist" id="{gid}"><left>{left}</left><top>0</top><width>{width}</width><height>100</height><orientation>horizontal</orientation><itemgap>18</itemgap><align>{align}</align><onup>{up}</onup><ondown>{down}</ondown>{btns}</control>
<control type="grouplist"><left>{left}</left><top>0</top><width>{width}</width><height>100</height><orientation>horizontal</orientation><itemgap>18</itemgap><align>{align}</align>{osd_icons(defs)}</control>'''

put('VideoOSD.xml', window(f'''
<control type="button"><left>0</left><top>0</top><width>1920</width><height>1080</height><texturefocus/><texturenofocus/><onclick>Close</onclick></control>
{img('common/grad-up.png', h=360, color='F2000000')}
{img('common/grad-down.png', t=560, h=520, color='FA000000')}
<control type="group"><left>100</left><top>56</top><animation effect="slide" start="0,-60" end="0,0" time="400" tween="cubic" easing="out">WindowOpen</animation>
 {lbl('$VAR[VideoTitle]', l=0, t=0, w=1300, h=60, font='f_h2', color='white')}
 {lbl('$VAR[VideoSub]', l=0, t=58, w=1300, h=38, font='f_bodyM', color='muted')}
</control>
<include>Clock</include>
<control type="group"><top>0</top><animation effect="slide" start="0,120" end="0,0" time="450" tween="cubic" easing="out">WindowOpen</animation><animation effect="slide" start="0,0" end="0,120" time="250">WindowClose</animation>
 <control type="button" id="87"><left>100</left><top>842</top><width>1720</width><height>40</height><texturefocus/><texturenofocus/><label/>
  <onleft>StepBack</onleft><onright>StepForward</onright><ondown>200</ondown><onup>200</onup><onclick>Close</onclick></control>
 {PROG_BAR(858)}
 {TIMES(880)}
 <control type="group"><left>0</left><top>940</top>
  <control type="group" id="200">
   {osd_group(201, VOSD, 'center', 560, 800, 87, 87)}
   {osd_group(202, VOSD2, 'right', 1340, 480, 87, 87)}
  </control>
  {lbl('$INFO[System.CurrentControl]', l=100, t=26, w=450, h=46, font='f_bodyM', color='accent3')}
 </control>
</control>''', extra='<defaultcontrol always="true">603</defaultcontrol><depth>DepthOSD</depth>' + anim_fade(), type_='dialog').replace(f'<control type="grouplist" id="201">', f'<control type="grouplist" id="201"><onright>202</onright>').replace(f'<control type="grouplist" id="202">', f'<control type="grouplist" id="202"><onleft>201</onleft>'))

# music now playing ---------------------------------------------------------------------------
put('MusicVisualisation.xml', window(f'''
{img('common/white.png', color='bg')}
<control type="visualisation" id="2"><left>0</left><top>0</top><width>1920</width><height>1080</height><visible>!Skin.HasSetting(hideviz)</visible></control>
<!-- record view: the visualiser glows behind, dimmed so the type stays readable -->
<control type="group"><visible>!Skin.HasSetting(vizfull) | !Visualisation.Enabled</visible>
<animation effect="fade" time="400">VisibleChange</animation>
{img('common/white.png', color='A60A0A0A', vis='!Skin.HasSetting(hideviz)')}
<!-- giant record, cropped off the right edge -->
<control type="group"><left>1060</left><top>-70</top><width>1220</width><height>1220</height>
 <animation type="WindowOpen"><effect type="fade" start="0" end="100" time="600"/><effect type="slide" start="360,0" end="0,0" time="1100" tween="cubic" easing="out"/></animation>
 <control type="group"><animation effect="rotate" end="-360" center="610,610" time="2600" loop="true" condition="Player.Playing">Conditional</animation>
  {img('osd/record.png', w=1220, h=1220)}
  {img('common/circle.png', l=366, t=366, w=488, h=488, color='panel2')}
  <control type="image"><left>366</left><top>366</top><width>488</width><height>488</height><texture diffuse="masks/circle.png" background="true">$INFO[Player.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
  {img('common/circle.png', l=600, t=600, w=20, h=20, color='bg')}
 </control>
</control>
<!-- tonearm: rests on the grooves while playing, lifts away when paused -->
<control type="image"><left>1300</left><top>40</top><width>580</width><height>435</height><texture>osd/arm.png</texture>
 <animation effect="rotate" start="0" end="-18" center="1822,98" time="900" tween="cubic" easing="out" condition="!Player.Playing" reversible="true">Conditional</animation>
 <animation type="WindowOpen"><effect type="rotate" start="-22" end="0" center="1822,98" time="1300" delay="300" tween="cubic" easing="out"/></animation></control>

<!-- track info, left column -->
<control type="group"><left>96</left><top>200</top>{RISE(150)}
 <control type="image"><left>0</left><top>0</top><width>84</width><height>84</height><texture diffuse="masks/thumb.png" background="true">$INFO[Player.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
 {lbl('$INFO[MusicPlayer.Album]', l=104, t=8, w=760, h=38, font='f_bodyB')}
 {lbl('$INFO[MusicPlayer.Year]$INFO[MusicPlayer.TrackNumber,  ·  Track ,]', l=104, t=46, w=760, h=30, font='f_tiny', color='muted')}
 <control type="label"><left>-4</left><top>110</top><width>900</width><height>290</height><font>f_hero</font><textcolor>white</textcolor><wrapmultiline>true</wrapmultiline><aligny>center</aligny><label>$INFO[MusicPlayer.Title]</label></control>
 {lbl('$INFO[MusicPlayer.Artist]', l=0, t=410, w=880, h=50, font='f_title', color='FFCFCBC4')}
 {lbl('$INFO[MusicPlayer.Time]', l=0, t=500, w=330, h=80, font='f_time', color='text')}
 {lbl('/ $INFO[MusicPlayer.Duration]', l=250, t=522, w=300, h=50, font='f_tag', color='dim', vis='String.IsEmpty(MusicPlayer.Time) | !Integer.IsGreater(Player.TimeRemaining(hh),0)')}
 <control type="group"><left>720</left><top>526</top><visible>!String.IsEmpty(MusicPlayer.Codec)</visible>
  <control type="image"><width>140</width><height>34</height><texture border="14,0,14,0" colordiffuse="accent">common/tag.png</texture></control>
  {lbl('$INFO[MusicPlayer.Codec]', w=140, h=34, font='f_tag', color='onfocus', align='center')}
 </control>
 <control type="group"><top>596</top>
  <control type="progress"><left>0</left><top>0</top><width>860</width><height>4</height><info>Player.Progress</info></control>
 </control>
 <control type="group"><top>640</top><visible>!String.IsEmpty(MusicPlayer.offset(1).Title)</visible>
  {lbl('NEXT', l=0, t=0, w=90, h=40, font='f_tag', color='accent')}
  {lbl('$INFO[MusicPlayer.offset(1).Title][COLOR muted]$INFO[MusicPlayer.offset(1).Artist,  —  ][/COLOR]', l=90, t=0, w=780, h=40, font='f_bodyM', color='text')}
 </control>
 <control type="grouplist"><top>700</top><width>860</width><height>40</height><orientation>horizontal</orientation><itemgap>12</itemgap><usecontrolcoords>true</usecontrolcoords>
  <control type="group"><width>150</width><height>36</height><visible>Playlist.IsRandom</visible><control type="image"><width>150</width><height>36</height><texture border="14,0,14,0" colordiffuse="glass2">common/tag.png</texture></control>{lbl('Shuffle', w=150, h=36, font='f_tag', color='text', align='center')}</control>
  <control type="group"><width>150</width><height>36</height><visible>Playlist.IsRepeat | Playlist.IsRepeatOne</visible><control type="image"><width>150</width><height>36</height><texture border="14,0,14,0" colordiffuse="glass2">common/tag.png</texture></control>{lbl('Repeat', w=150, h=36, font='f_tag', color='text', align='center')}</control>
 </control>
</control>
{LOGO(96, 46)}
{lbl('Now playing', l=300, t=50, w=400, h=40, font='f_tag', color='muted')}
{img('common/grain.png', color='4DFFFFFF')}
</control>
<!-- full-screen visualiser: a slim caption, the rest is the show -->
<control type="group"><visible>Skin.HasSetting(vizfull) + Visualisation.Enabled</visible>
<animation effect="fade" time="400">VisibleChange</animation>
{img('common/grad-down.png', t=760, h=320, color='D9000000')}
<control type="group"><left>96</left><top>904</top>
 <control type="image"><left>0</left><top>0</top><width>96</width><height>96</height><texture diffuse="masks/thumb.png" background="true">$INFO[Player.Art(thumb)]</texture><aspectratio>scale</aspectratio></control>
 {lbl('$INFO[MusicPlayer.Title]', l=124, t=2, w=1300, h=52, font='f_title', color='white')}
 {lbl('$INFO[MusicPlayer.Artist]$INFO[MusicPlayer.Album,  ·  ]', l=124, t=54, w=1100, h=40, font='f_bodyM', color='FFCFCBC4')}
 {lbl('$INFO[MusicPlayer.Time]  /  $INFO[MusicPlayer.Duration]', l=1300, t=54, w=428, h=40, font='f_tag', color='muted', align='right')}
 <control type="progress"><left>124</left><top>104</top><width>1604</width><height>3</height><info>Player.Progress</info></control>
</control>
{lbl('$INFO[Visualisation.Preset]', l=1300, t=40, w=524, h=40, font='f_tag', color='muted', align='right')}
</control>
''', extra='' + anim_fade(600, 300)))

MOSD = [
    (701, 'shuffle', 'Shuffle', 'PlayerControl(Random)', None, False),
    (702, 'prev', 'Previous', 'PlayerControl(Previous)', None, False),
    (703, 'pause', 'Pause', 'PlayerControl(Play)', '!Player.Paused', True),
    (704, 'play', 'Play', 'PlayerControl(Play)', 'Player.Paused', True),
    (705, 'next', 'Next', 'PlayerControl(Next)', None, False),
    (706, 'repeat', 'Repeat', 'PlayerControl(Repeat)', None, False),
    (707, 'list', 'Playlist', 'ActivateWindow(musicplaylist)', None, False),
    (708, 'full', 'Visualiser full screen', 'Skin.ToggleSetting(vizfull)', 'Visualisation.Enabled + !Skin.HasSetting(vizfull)', False),
    (710, 'list', 'Back to the record', 'Skin.ToggleSetting(vizfull)', 'Visualisation.Enabled + Skin.HasSetting(vizfull)', False),
    (711, 'av-prism', 'Visualiser style', 'ActivateWindow(visualisationpresetlist)', 'Visualisation.HasPresets', False),
    (709, 'stop', 'Stop', 'PlayerControl(Stop)', None, False),
]
put('MusicOSD.xml', window(f'''
{img('common/grad-down.png', t=760, h=320, color='F20A0A0A')}
<control type="group"><top>950</top><animation effect="slide" start="0,140" end="0,0" time="450" tween="cubic" easing="out">WindowOpen</animation><animation effect="slide" start="0,0" end="0,140" time="250">WindowClose</animation>
 {osd_group(200, MOSD, 'center', 360, 1200, 200, 200)}
 {lbl('$INFO[System.CurrentControl]', l=100, t=26, w=400, h=46, font='f_bodyM', color='accent3')}
</control>''', extra='<defaultcontrol always="true">703</defaultcontrol><depth>DepthOSD</depth>' + anim_fade(), type_='dialog'))

# --------------------------------------------------------------------------------------------
# DIALOG KIT
def dialog_frame(w, h, heading_id=None, heading='', inner='', dim=True, close=True):
    head = lbl(heading, l=50, t=34, w=w - 140, h=50, font='f_h2', color='white', idattr=f' id="{heading_id}"' if heading_id else '') if (heading_id or heading) else ''
    d = img('common/white.png', l=-2000, t=-2000, w=6000, h=6000, color='B3000000') if dim else ''
    c = f'<control type="button"><left>-2000</left><top>-2000</top><width>6000</width><height>6000</height><texturefocus/><texturenofocus/><onclick>Action(close)</onclick></control>' if close else ''
    return f'''{d}{c}<control type="group"><centerleft>50%</centerleft><centertop>50%</centertop><width>{w}</width><height>{h}</height>{POP}
 <control type="image"><left>-60</left><top>-40</top><width>{w + 120}</width><height>{h + 120}</height><texture border="70" colordiffuse="E6000000">frames/shadow.png</texture></control>
 <control type="image"><left>0</left><top>0</top><width>{w}</width><height>{h}</height><texture border="32" colordiffuse="panel">common/rr32.png</texture></control>
 <control type="image"><left>-48</left><top>-48</top><width>{w + 96}</width><height>{h + 96}</height><texture border="70" colordiffuse="26FFFFFF">frames/glow.png</texture></control>
 {img('common/white.png', l=50, t=0, w=120, h=4, color='accent')}
 {head}{inner}</control>'''

def dbtn(cid, label, w=280, extra=''):
    return f'''<control type="button" id="{cid}"><width>{w}</width><height>76</height><label>{label}</label><align>center</align><textoffsetx>16</textoffsetx><font>f_bodyB</font>
<texturefocus border="32" colordiffuse="accent">common/pill.png</texturefocus><texturenofocus border="32" colordiffuse="glass2">common/pill.png</texturenofocus>{extra}</control>'''

# Confirm (OK / YesNo / Progress)
put('DialogConfirm.xml', window(dialog_frame(1100, 560, close=False, inner=f'''
 {lbl('', l=50, t=34, w=1000, h=50, font='f_h2', color='white', idattr=' id="1"')}
 <control type="textbox" id="9"><left>50</left><top>110</top><width>1000</width><height>280</height><font>f_body</font><textcolor>text</textcolor></control>
 <control type="progress" id="20"><left>50</left><top>396</top><width>1000</width><height>10</height></control>
 <control type="grouplist" id="9000"><left>50</left><top>440</top><width>1000</width><height>80</height><orientation>horizontal</orientation><align>right</align><itemgap>16</itemgap>
  {dbtn(11, '')}{dbtn(10, '')}{dbtn(12, '')}
 </control>'''), extra='<defaultcontrol always="true">9000</defaultcontrol><depth>DepthDialog+</depth>', type_='dialog'))

put('DialogExtendedProgressBar.xml', window(f'''
<control type="group"><right>70</right><top>120</top><width>620</width><height>130</height>
 <animation effect="slide" start="700,0" end="0,0" time="500" tween="cubic" easing="out">WindowOpen</animation><animation effect="slide" start="0,0" end="700,0" time="300">WindowClose</animation>
 <control type="image"><width>620</width><height>130</height><texture border="24" colordiffuse="panel">common/rr24.png</texture></control>
 {img('common/spinner.png', l=26, t=34, w=60, h=60, color='accent', anim='<animation effect="rotate" end="-360" center="56,64" time="1000" loop="true" condition="true">Conditional</animation>')}
 <control type="label" id="30"><left>110</left><top>18</top><width>480</width><height>40</height><font>f_bodyB</font></control>
 <control type="label" id="31"><left>110</left><top>56</top><width>480</width><height>34</height><font>f_small</font><textcolor>muted</textcolor></control>
 <control type="progress" id="32"><left>110</left><top>98</top><width>480</width><height>6</height></control>
</control>''', type_='dialog'))

put('DialogBusy.xml', window(f'''
<control type="group"><centerleft>50%</centerleft><centertop>50%</centertop><width>140</width><height>140</height>{anim_fade(300,200)}
 {img('common/circle.png', color='CC0A0A0A')}
 {img('common/spinner.png', l=20, t=20, w=100, h=100, color='accent', anim='<animation effect="rotate" end="-360" center="70,70" time="900" loop="true" condition="true">Conditional</animation>')}
 {img('common/spinner.png', l=38, t=38, w=64, h=64, color='accent3', anim='<animation effect="rotate" end="360" center="70,70" time="1400" loop="true" condition="true">Conditional</animation>')}
</control>''', extra='<depth>DepthMax</depth>', type_='dialog'))

put('DialogNotification.xml', window(f'''
<control type="group"><right>70</right><top>60</top><width>640</width><height>140</height>
 <animation effect="slide" start="720,0" end="0,0" time="500" tween="back" easing="out">WindowOpen</animation><animation effect="slide" start="0,0" end="720,0" time="300" tween="cubic" easing="in">WindowClose</animation>
 <control type="image"><left>-40</left><top>-30</top><width>720</width><height>210</height><texture border="70" colordiffuse="CC000000">frames/shadow.png</texture></control>
 <control type="image"><width>640</width><height>140</height><texture border="24" colordiffuse="panel">common/rr24.png</texture></control>
 {img('common/white.png', l=0, t=30, w=5, h=80, color='accent')}
 <control type="image" id="400"><left>30</left><top>30</top><width>80</width><height>80</height><aspectratio>keep</aspectratio></control>
 <control type="fadelabel" id="401"><left>132</left><top>24</top><width>480</width><height>44</height><font>f_bodyB</font><textcolor>white</textcolor></control>
 <control type="fadelabel" id="402"><left>132</left><top>70</top><width>480</width><height>44</height><font>f_small</font><textcolor>muted</textcolor></control>
</control>''', extra='<depth>DepthOSD+</depth>', type_='dialog'))

put('DialogVolumeBar.xml', window(f'''
<control type="group"><centerleft>50%</centerleft><top>50</top><width>560</width><height>90</height>{anim_fade(200, 300)}
 <control type="image"><width>560</width><height>90</height><texture border="32" colordiffuse="panel">common/pill.png</texture></control>
 {img('icons/vol.png', l=34, t=27, w=36, h=36, vis='!Player.Muted')}{img('icons/mute.png', l=34, t=27, w=36, h=36, color='accent', vis='Player.Muted')}
 <control type="progress" id="29999"><left>96</left><top>40</top><width>340</width><height>10</height><info>Player.Volume</info></control>
 {lbl('$INFO[Player.Volume]', l=440, t=0, w=96, h=90, font='f_mono', align='right')}
</control>''', extra='<depth>DepthOSD</depth>', type_='dialog'))

# Select
def select_layouts(w):
    return f'''<itemlayout width="{w}" height="80">
  <control type="image"><left>20</left><top>16</top><width>48</width><height>48</height><texture>$INFO[ListItem.Icon]</texture><aspectratio>keep</aspectratio><visible>!String.IsEmpty(ListItem.Icon) + !String.IsEqual(ListItem.Icon,DefaultFolder.png)</visible></control>
  {lbl('$INFO[ListItem.Label]', l=30, t=0, w=w - 260, h=80, font='f_bodyM')}{lbl('$INFO[ListItem.Label2]', l=w - 260, t=0, w=230, h=80, font='f_small', color='dim', align='right')}
  {img('icons/check.png', l=w - 56, t=26, w=28, h=28, color='accent', vis='ListItem.IsSelected')}</itemlayout>
 <focusedlayout width="{w}" height="80"><control type="image"><width>{w}</width><height>80</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus(3) | Control.HasFocus(6)</visible></control>
  {lbl('$INFO[ListItem.Label]', l=30, t=0, w=w - 260, h=80, font='f_bodyB', color='white', scroll=True)}{lbl('$INFO[ListItem.Label2]', l=w - 260, t=0, w=230, h=80, font='f_small', color='white', align='right')}
  {img('icons/check.png', l=w - 56, t=26, w=28, h=28, color='white', vis='ListItem.IsSelected')}</focusedlayout>'''

def detailed_layouts(w):
    return f'''<itemlayout width="{w}" height="140">
  <control type="image"><left>20</left><top>20</top><width>100</width><height>100</height><texture>$INFO[ListItem.Icon]</texture><aspectratio>keep</aspectratio></control>
  {lbl('$INFO[ListItem.Label]', l=140, t=16, w=w - 170, h=44, font='f_bodyM')}{tbox('$INFO[ListItem.Label2]', 140, 62, w - 170, 64, font='f_small', color='dim')}</itemlayout>
 <focusedlayout width="{w}" height="140"><control type="image"><width>{w}</width><height>140</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus(6)</visible></control>
  <control type="image"><left>20</left><top>20</top><width>100</width><height>100</height><texture>$INFO[ListItem.Icon]</texture><aspectratio>keep</aspectratio></control>
  {lbl('$INFO[ListItem.Label]', l=140, t=16, w=w - 170, h=44, font='f_bodyB', color='white', scroll=True)}{tbox('$INFO[ListItem.Label2]', 140, 62, w - 170, 64, font='f_small', color='white')}</focusedlayout>'''

put('DialogSelect.xml', window(dialog_frame(1240, 840, close=True, inner=f'''
 {lbl('', l=50, t=34, w=1100, h=50, font='f_h2', color='white', idattr=' id="1"')}
 <control type="list" id="3"><left>30</left><top>110</top><width>860</width><height>700</height><onright>61</onright><onleft>9001</onleft><pagecontrol>61</pagecontrol>{select_layouts(860)}</control>
 <control type="list" id="6"><left>30</left><top>110</top><width>860</width><height>700</height><onright>61</onright><onleft>9001</onleft><pagecontrol>61</pagecontrol>{detailed_layouts(860)}</control>
 <control type="scrollbar" id="61"><left>900</left><top>110</top><height>700</height><onleft condition="Control.IsVisible(3)">3</onleft><onleft condition="Control.IsVisible(6)">6</onleft><onright>9001</onright></control>
 <control type="grouplist" id="9001"><left>930</left><top>110</top><width>280</width><height>500</height><itemgap>14</itemgap><onleft condition="Control.IsVisible(3)">3</onleft><onleft condition="Control.IsVisible(6)">6</onleft>
  {dbtn(5, '', 280)}{dbtn(8, '', 280)}{dbtn(7, '$LOCALIZE[222]', 280)}
 </control>
 {lbl('$INFO[Container(3).NumItems,, items]', l=930, t=770, w=280, h=40, font='f_small', color='dim', align='right')}'''), extra='<defaultcontrol always="true">3</defaultcontrol><depth>DepthDialog</depth>', type_='dialog'))

put('DialogContextMenu.xml', window(f'''
<control type="image"><left>-1920</left><top>-1080</top><width>5760</width><height>3240</height><texture colordiffuse="99000000">common/white.png</texture>{anim_fade(250,150)}</control>
<control type="button"><left>-1920</left><top>-1080</top><width>5760</width><height>3240</height><texturefocus/><texturenofocus/><onclick>Action(close)</onclick></control>
<control type="group">{POP}
 <control type="image" id="999"><left>0</left><top>0</top><width>500</width><height>760</height><texture border="24" colordiffuse="panel">common/rr24.png</texture></control>
 <control type="grouplist" id="996"><left>0</left><top>0</top><width>500</width><height max="760">auto</height><itemgap>0</itemgap><usecontrolcoords>true</usecontrolcoords></control>
</control>
<control type="button" id="1000"><width>500</width><height>76</height><font>f_bodyM</font><textoffsetx>28</textoffsetx>
 <texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus/></control>''', extra='<defaultcontrol>996</defaultcontrol><coordinates><left>0</left><top>0</top></coordinates><depth>DepthDialog+</depth>', type_='dialog'))

# Keyboard
ROWS = [list(range(100, 113)), list(range(120, 133)), list(range(140, 153)), list(range(160, 173))]
kb_rows = ''
for r, ids in enumerate(ROWS):
    keys = ''.join(f'''<control type="button" id="{k}"><width>104</width><height>92</height><font>f_key</font><align>center</align><aligny>center</aligny><textoffsetx>0</textoffsetx>
<texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass">common/rr16.png</texturenofocus>
<onup>{ROWS[r - 1][i] if r > 0 else 312}</onup><ondown>{ROWS[r + 1][i] if r < 3 else 302}</ondown></control>''' for i, k in enumerate(ids))
    kb_rows += f'<control type="grouplist"><left>0</left><top>{r * 102}</top><width>1600</width><height>92</height><orientation>horizontal</orientation><itemgap>10</itemgap><align>center</align><onright>300</onright>{keys}</control>'
fkey = lambda cid, label, w: f'''<control type="radiobutton" id="{cid}"><width>{w}</width><height>84</height><label>{label}</label><align>center</align><textoffsetx>0</textoffsetx><font>f_bodyB</font>
<texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus border="16" colordiffuse="glass2">common/rr16.png</texturenofocus>
<textureradioonfocus/><textureradioonnofocus/><textureradioofffocus/><textureradiooffnofocus/><onup>160</onup><ondown>100</ondown></control>'''
put('DialogKeyboard.xml', window(f'''
{img('common/white.png', l=0, t=0, w=1920, h=1080, color='B3000000')}
<control type="group"><left>0</left><top>340</top>{'<animation effect="slide" start="0,800" end="0,0" time="450" tween="cubic" easing="out">WindowOpen</animation><animation effect="slide" start="0,0" end="0,800" time="300" tween="cubic" easing="in">WindowClose</animation>'}
 <control type="image"><left>0</left><top>0</top><width>1920</width><height>760</height><texture colordiffuse="panel">common/white.png</texture></control>
 {img('common/white.png', l=0, t=0, w=1920, h=3, color='accent')}
 <control type="label" id="311"><left>160</left><top>30</top><width>1600</width><height>50</height><font>f_title</font><textcolor>muted</textcolor><align>center</align></control>
 <control type="edit" id="312"><left>260</left><top>92</top><width>1400</width><height>96</height><font>f_h2</font><align>center</align><textoffsetx>30</textoffsetx>
  <texturefocus border="32" colordiffuse="accentdim">common/pill.png</texturefocus><texturenofocus border="32" colordiffuse="glass2">common/pill.png</texturenofocus><ondown>100</ondown></control>
 <control type="group"><left>0</left><top>220</top>
  <control type="group"><left>-60</left>{kb_rows}</control>
  <control type="grouplist"><left>260</left><top>412</top><width>1400</width><height>84</height><orientation>horizontal</orientation><itemgap>12</itemgap><align>center</align>
   {fkey(302, 'Shift', 150)}{fkey(303, 'Caps', 150)}{fkey(304, '#@!', 150)}{fkey(32, 'Space', 380)}{fkey(305, '&lt;', 100)}{fkey(306, '&gt;', 100)}{fkey(8, 'Delete', 150)}
  </control>
  <control type="grouplist" id="9010"><right>40</right><top>0</top><width>230</width><height>400</height><itemgap>14</itemgap><onleft>112</onleft>
   {dbtn(300, '$LOCALIZE[186]', 230)}{dbtn(301, '$LOCALIZE[222]', 230)}
  </control>
 </control>
 <control type="label" id="313"><left>260</left><top>190</top><width>600</width><height>30</height><font>f_small</font><textcolor>accent3</textcolor></control>
 <control type="label" id="314"><left>860</left><top>190</top><width>800</width><height>30</height><font>f_small</font></control>
</control>''', extra='<defaultcontrol always="true">300</defaultcontrol><depth>DepthDialog+</depth>', type_='dialog'))

# Numeric
nb = lambda cid, label, oc_extra='': f'''<control type="button" id="{cid}"><width>150</width><height>110</height><label>{label}</label><font>f_h2</font><align>center</align><textoffsetx>0</textoffsetx>
<texturefocus border="24" colordiffuse="accent">common/rr24.png</texturefocus><texturenofocus border="24" colordiffuse="glass">common/rr24.png</texturenofocus></control>'''
pad = ''
grid = [[17, 18, 19], [14, 15, 16], [11, 12, 13], [20, 10, 22]]
labels = {10: '0', 11: '1', 12: '2', 13: '3', 14: '4', 15: '5', 16: '6', 17: '7', 18: '8', 19: '9', 20: '&lt;', 22: '&gt;'}
for r, row in enumerate(grid):
    for c, cid in enumerate(row):
        up = grid[r - 1][c] if r > 0 else 21
        dn = grid[r + 1][c] if r < 3 else 21
        lf = row[c - 1] if c > 0 else row[-1]
        rt = row[c + 1] if c < 2 else row[0]
        pad += f'''<control type="button" id="{cid}"><left>{70 + c * 165}</left><top>{210 + r * 122}</top><width>150</width><height>110</height><label>{labels[cid]}</label><font>f_h2</font><align>center</align><textoffsetx>0</textoffsetx>
<texturefocus border="24" colordiffuse="accent">common/rr24.png</texturefocus><texturenofocus border="24" colordiffuse="glass">common/rr24.png</texturenofocus><onup>{up}</onup><ondown>{dn}</ondown><onleft>{lf}</onleft><onright>{rt}</onright></control>'''
pad += f'''<control type="button" id="23"><left>70</left><top>706</top><width>150</width><height>110</height><label>Del</label><font>f_title</font><align>center</align><textoffsetx>0</textoffsetx><onup>20</onup><onright>21</onright><onleft>21</onleft></control>
<control type="button" id="21"><left>235</left><top>706</top><width>315</width><height>110</height><label>$LOCALIZE[186]</label><font>f_bodyB</font><align>center</align><textoffsetx>0</textoffsetx>
<texturefocus border="32" colordiffuse="accent">common/pill.png</texturefocus><texturenofocus border="32" colordiffuse="glass2">common/pill.png</texturenofocus><onup>10</onup><onleft>23</onleft><onright>23</onright></control>'''
put('DialogNumeric.xml', window(dialog_frame(620, 860, close=False, inner=f'''
 {lbl('', l=50, t=34, w=520, h=50, font='f_h2', color='white', idattr=' id="4"')}
 <control type="textbox" id="1"><left>50</left><top>110</top><width>520</width><height>80</height><font>f_h2</font><textcolor>accent3</textcolor><align>center</align></control>
 {pad}'''), extra='<defaultcontrol always="true">21</defaultcontrol>', type_='dialog'))

put('DialogSlider.xml', window(dialog_frame(900, 260, close=False, inner=f'''
 <control type="label" id="10"><left>50</left><top>34</top><width>620</width><height>50</height><font>f_title</font><textcolor>white</textcolor></control>
 <control type="label" id="12"><left>620</left><top>34</top><width>230</width><height>50</height><font>f_mono</font><textcolor>accent3</textcolor><align>right</align></control>
 <control type="slider" id="11"><left>50</left><top>140</top><width>800</width><height>40</height><texturesliderbar border="3" colordiffuse="33FFFFFF">common/rr8.png</texturesliderbar><textureslidernib>common/nib.png</textureslidernib><textureslidernibfocus colordiffuse="accent">common/nib.png</textureslidernibfocus></control>'''),
    extra='<defaultcontrol always="true">11</defaultcontrol>', type_='dialog'))

put('DialogTextViewer.xml', window(dialog_frame(1500, 900, close=True, inner=f'''
 {lbl('', l=50, t=34, w=1300, h=50, font='f_h2', color='white', idattr=' id="1"')}
 <control type="textbox" id="5"><left>50</left><top>110</top><width>1360</width><height>740</height><font>f_small</font><textcolor>text</textcolor><pagecontrol>3000</pagecontrol></control>
 <control type="scrollbar" id="3000"><left>1440</left><top>110</top><height>740</height></control>
 <control type="button" id="1000"><left>0</left><top>0</top><width>1</width><height>1</height><texturefocus/><texturenofocus/><label/><onup>3000</onup><ondown>3000</ondown><onright>3000</onright></control>'''),
    extra='<defaultcontrol always="true">1000</defaultcontrol>', type_='dialog'))

# power menu
POWER = [('$LOCALIZE[13016]', 'Powerdown()', 'System.CanPowerDown', 'power'), ('$LOCALIZE[13013]', 'Reboot()', 'System.CanReboot', 'refresh'),
         ('$LOCALIZE[13011]', 'Suspend()', 'System.CanSuspend', 'clock'), ('$LOCALIZE[13012]', 'Quit()', '!System.Platform.Linux.RaspberryPi | System.ShowExitButton', 'logout'),
         ('$LOCALIZE[20126]', 'System.LogOff', 'System.HasLoginScreen | Integer.IsGreater(System.ProfileCount,1)', 'av-bolt'),
         ('Kodi settings', 'ActivateWindow(Settings)', 'true', 'settings')]
items = ''.join(f'<item><label>{l}</label><onclick>{oc}</onclick><icon>icons/{ic}.png</icon><visible>{v}</visible></item>' for l, oc, v, ic in POWER)
put('DialogButtonMenu.xml', window(dialog_frame(1300, 460, heading='Power', close=True, inner=f'''
 <control type="panel" id="9000"><left>40</left><top>120</top><width>1240</width><height>300</height><orientation>horizontal</orientation>
  <itemlayout width="205" height="300"><control type="image"><left>10</left><top>0</top><width>185</width><height>280</height><texture border="24" colordiffuse="glass">common/rr24.png</texture></control>
   {img('$INFO[ListItem.Icon]', l=62, t=60, w=80, h=80, color='muted')}{tbox('$INFO[ListItem.Label]', 20, 170, 165, 90, font='f_smallM', color='text', extra='<align>center</align>')}</itemlayout>
  <focusedlayout width="205" height="300"><control type="group"><animation effect="zoom" start="100" end="105" center="102,140" time="250" tween="back">Focus</animation>
   <control type="image"><left>10</left><top>0</top><width>185</width><height>280</height><texture border="24" colordiffuse="accent">common/rr24.png</texture></control>
   {img('$INFO[ListItem.Icon]', l=62, t=60, w=80, h=80, color='white')}{tbox('$INFO[ListItem.Label]', 20, 170, 165, 90, font='f_smallM', color='white', extra='<align>center</align>')}</control></focusedlayout>
  <content>{items}</content>
 </control>'''), extra='<defaultcontrol always="true">9000</defaultcontrol>', type_='dialog'))

put('DialogFavourites.xml', window(dialog_frame(1100, 860, close=True, inner=f'''
 {lbl('$LOCALIZE[1036]', l=50, t=34, w=1000, h=50, font='f_h2', color='white', idattr=' id="2"')}
 <control type="panel" id="450"><left>30</left><top>110</top><width>1010</width><height>720</height><onright>60</onright><pagecontrol>60</pagecontrol>{select_layouts(1010).replace('Control.HasFocus(3) | Control.HasFocus(6)', 'Control.HasFocus(450)')}</control>
 <control type="scrollbar" id="60"><left>1050</left><top>110</top><height>720</height><onleft>450</onleft></control>'''), extra='<defaultcontrol always="true">450</defaultcontrol>', type_='dialog'))

# --------------------------------------------------------------------------------------------
# SETTINGS FAMILY: shared templates
def setting_templates(w):
    return f'''
 <control type="button" id="7"><width>{w}</width><height>78</height><font>f_bodyM</font><textoffsetx>30</textoffsetx><label2/></control>
 <control type="radiobutton" id="8"><width>{w}</width><height>78</height><font>f_bodyM</font></control>
 <control type="spincontrolex" id="9"><width>{w}</width><height>78</height><font>f_bodyM</font></control>
 <control type="image" id="11"><width>{w}</width><height>2</height><texture colordiffuse="line">common/white.png</texture></control>
 <control type="edit" id="12"><width>{w}</width><height>78</height><font>f_bodyM</font></control>
 <control type="sliderex" id="13"><width>{w}</width><height>78</height><font>f_bodyM</font></control>
 <control type="label" id="14"><width>{w}</width><height>64</height><font>f_tag</font><textcolor>accent3</textcolor><textoffsetx>30</textoffsetx><aligny>bottom</aligny></control>
 <control type="colorbutton" id="15"><width>{w}</width><height>78</height><font>f_bodyM</font><textoffsetx>30</textoffsetx><texturefocus border="16" colordiffuse="accentdim">common/rr16.png</texturefocus><texturenofocus/><colorwidth>40</colorwidth><colorheight>40</colorheight><colorposx>-30</colorposx></control>'''

put('SettingsCategory.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[5]"/><param name="sub" value=""/></include>
<control type="label" id="2"><left>446</left><top>74</top><width>1000</width><height>30</height><font>f_small</font><textcolor>muted</textcolor></control>
<control type="grouplist" id="3"><left>70</left><top>160</top><width>420</width><height>880</height><itemgap>6</itemgap><onright>5</onright>{RISE(100)}</control>
<control type="button" id="10"><width>420</width><height>76</height><font>f_bodyM</font><textoffsetx>30</textoffsetx><textcolor>muted</textcolor><focusedcolor>white</focusedcolor>
 <texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus/><alttexturefocus border="16" colordiffuse="accent">common/rr16.png</alttexturefocus><alttexturenofocus border="16" colordiffuse="accentsoft">common/rr16.png</alttexturenofocus></control>
<control type="image"><left>540</left><top>150</top><width>1300</width><height>720</height><texture border="32" colordiffuse="99140F20">common/rr32.png</texture></control>
<control type="grouplist" id="5"><left>570</left><top>170</top><width>1240</width><height>680</height><itemgap>4</itemgap><pagecontrol>60</pagecontrol><onleft>3</onleft><onright>60</onright>{RISE(200)}</control>
<control type="scrollbar" id="60"><left>1850</left><top>170</top><height>680</height><onleft>5</onleft></control>
{setting_templates(1240)}
<control type="textbox" id="6"><left>560</left><top>900</top><width>1280</width><height>150</height><font>f_small</font><textcolor>muted</textcolor></control>
<control type="radiobutton" id="20"><left>70</left><top>990</top><width>420</width><height>70</height><label>$LOCALIZE[10036]</label><textcolor>dim</textcolor><onup>3</onup><onright>5</onright>
 <textureradioonfocus/><textureradioonnofocus/><textureradioofffocus/><textureradiooffnofocus/></control>
''', extra='<defaultcontrol always="true">3</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

def dialog_settings(addon=False):
    cats = f'''<control type="grouplist" id="3"><left>40</left><top>110</top><width>340</width><height>700</height><itemgap>6</itemgap><onright>5</onright></control>
 <control type="button" id="10"><width>340</width><height>72</height><font>f_bodyM</font><textcolor>muted</textcolor><focusedcolor>white</focusedcolor>
  <texturefocus border="16" colordiffuse="accent">common/rr16.png</texturefocus><texturenofocus/><alttexturefocus border="16" colordiffuse="accent">common/rr16.png</alttexturefocus><alttexturenofocus border="16" colordiffuse="accentsoft">common/rr16.png</alttexturenofocus></control>''' if addon else ''
    left = 400 if addon else 40
    w = 1600 - left - 380
    return window(dialog_frame(1600, 900, close=False, inner=f'''
 {lbl('', l=50, t=34, w=1400, h=50, font='f_h2', color='white', idattr=' id="2"')}
 {cats}
 <control type="grouplist" id="5"><left>{left}</left><top>110</top><width>{w}</width><height>700</height><itemgap>4</itemgap><pagecontrol>60</pagecontrol><onright>9000</onright>{'<onleft>3</onleft>' if addon else '<onleft>9000</onleft>'}</control>
 <control type="scrollbar" id="60"><left>{left + w + 8}</left><top>110</top><height>700</height><onleft>5</onleft><onright>9000</onright></control>
 {setting_templates(w)}
 {'<control type="textbox" id="6"><left>%d</left><top>820</top><width>%d</width><height>70</height><font>f_tiny</font><textcolor>dim</textcolor></control>' % (left, w) if addon else ''}
 <control type="grouplist" id="9000"><left>1260</left><top>110</top><width>300</width><height>400</height><itemgap>14</itemgap><onleft>5</onleft>
  {dbtn(28, '', 300)}{dbtn(29, '', 300)}{dbtn(30, '', 300)}
 </control>'''), extra='<defaultcontrol always="true">5</defaultcontrol><depth>DepthDialog</depth>', type_='dialog')

put('DialogSettings.xml', dialog_settings(False))
put('DialogAddonSettings.xml', dialog_settings(True))

SET_ITEMS = [
    ('$LOCALIZE[14200]', 'ActivateWindow(PlayerSettings)', 'play', 'true'),
    ('$LOCALIZE[14211]', 'ActivateWindow(MediaSettings)', 'film', 'true'),
    ('$LOCALIZE[14206]', 'ActivateWindow(InterfaceSettings)', 'grid', 'true'),
    ('Afterglow', 'ActivateWindow(SkinSettings)', 'star', 'true'),
    ('$LOCALIZE[14036]', 'ActivateWindow(ServiceSettings)', 'refresh', 'true'),
    ('$LOCALIZE[13000]', 'ActivateWindow(SystemSettings)', 'settings', 'true'),
    ('LibreELEC', 'RunAddon(service.libreelec.settings)', 'disk', 'System.AddonIsEnabled(service.libreelec.settings)'),
    ('$LOCALIZE[24001]', 'ActivateWindow(AddonBrowser)', 'addon', 'true'),
    ('$LOCALIZE[13200]', 'ActivateWindow(Profiles)', 'av-moon', 'true'),
    ('$LOCALIZE[10003]', 'ActivateWindow(FileManager)', 'folder', 'true'),
    ('$LOCALIZE[14204]', 'ActivateWindow(PVRSettings)', 'tv', 'true'),
    ('$LOCALIZE[138]', 'ActivateWindow(SystemInfo)', 'info', 'true'),
    ('$LOCALIZE[14111]', 'ActivateWindow(EventLog)', 'list', 'true'),
]
sitems = ''.join(f'<item><label>{l}</label><onclick>{oc}</onclick><icon>icons/{ic}.png</icon><visible>{v}</visible></item>' for l, oc, ic, v in SET_ITEMS)
put('Settings.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[5]"/><param name="sub" value="$INFO[System.FriendlyName]  ·  Kodi $INFO[System.BuildVersionShort]"/></include>
<control type="panel" id="9000"><left>80</left><top>190</top><width>1780</width><height>860</height><orientation>vertical</orientation>{RISE(150)}
 <itemlayout width="356" height="280"><control type="image"><left>10</left><top>10</top><width>336</width><height>260</height><texture border="24" colordiffuse="glass">common/rr24.png</texture></control>
  {img('$INFO[ListItem.Icon]', l=40, t=48, w=64, h=64, color='muted')}{lbl('$INFO[ListItem.Label]', l=40, t=170, w=290, h=60, font='f_title', color='text')}</itemlayout>
 <focusedlayout width="356" height="280"><control type="group"><animation effect="zoom" start="100" end="105" center="178,140" time="300" tween="back" easing="out">Focus</animation>
  <control type="image"><left>-38</left><top>-38</top><width>432</width><height>356</height><texture border="70" colordiffuse="focus">frames/glow.png</texture><visible>Control.HasFocus(9000)</visible></control>
  <control type="image"><left>10</left><top>10</top><width>336</width><height>260</height><texture border="24" colordiffuse="accentsoft">common/rr24.png</texture></control>
  {img('$INFO[ListItem.Icon]', l=40, t=48, w=64, h=64, color='accent')}{lbl('$INFO[ListItem.Label]', l=40, t=170, w=290, h=60, font='f_title', color='white')}</control></focusedlayout>
 <content>{sitems}</content>
</control>''', extra='<defaultcontrol always="true">9000</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skin_v12.py')).read())

sysbtn = lambda cid, label: f'<control type="button" id="{cid}"><width>380</width><height>76</height><label>{label}</label></control>'
put('SettingsSystemInfo.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[130]"/><param name="sub" value="$INFO[System.FriendlyName]"/></include>
<control type="grouplist" id="9000"><left>70</left><top>170</top><width>380</width><height>800</height><itemgap>8</itemgap><onright>30</onright>
 {sysbtn(95, '$LOCALIZE[20037]')}{sysbtn(94, '$LOCALIZE[13277]')}{sysbtn(96, '$LOCALIZE[13279]')}{sysbtn(97, '$LOCALIZE[13280]')}{sysbtn(98, '$LOCALIZE[13281]')}{sysbtn(99, '$LOCALIZE[19191]')}{sysbtn(100, '$LOCALIZE[12389]')}
</control>
<control type="image"><left>500</left><top>160</top><width>1340</width><height>860</height><texture border="32" colordiffuse="99140F20">common/rr32.png</texture></control>
<control type="grouplist"><left>540</left><top>190</top><width>1260</width><height>600</height><itemgap>0</itemgap>
 {''.join(f'<control type="label" id="{i}"><width>1260</width><height>52</height><font>f_bodyM</font></control>' for i in range(2, 13))}
</control>
<control type="textbox" id="30"><left>540</left><top>190</top><width>1240</width><height>800</height><font>f_small</font><pagecontrol>60</pagecontrol></control>
<control type="scrollbar" id="60"><left>1810</left><top>190</top><height>800</height><onleft>9000</onleft></control>
{lbl('$INFO[System.CPUUsage]   ·   Memory $INFO[System.Memory(used.percent)]   ·   CPU $INFO[System.CPUTemperature]', l=540, t=930, w=1260, h=50, font='f_mono', color='accent3')}
<control type="label" id="53"><left>540</left><top>970</top><width>1260</width><height>40</height><font>f_small</font><textcolor>dim</textcolor></control>
''', extra='<defaultcontrol always="true">95</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

put('SettingsProfile.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[13200]"/></include>
<control type="panel" id="2"><left>80</left><top>180</top><width>1760</width><height>560</height><orientation>vertical</orientation><ondown>4</ondown>
 <itemlayout width="290" height="330">{img('common/rr24.png', l=30, t=20, w=230, h=230, color='glass', extra='')}<control type="image"><left>50</left><top>40</top><width>190</width><height>190</height><texture diffuse="masks/square.png">$INFO[ListItem.Icon]</texture><aspectratio>scale</aspectratio></control>{lbl('$INFO[ListItem.Label]', l=0, t=264, w=290, h=44, font='f_bodyM', align='center')}</itemlayout>
 <focusedlayout width="290" height="330"><control type="group"><animation effect="zoom" start="100" end="106" center="145,135" time="300" tween="back" easing="out">Focus</animation>
  <control type="image"><left>-18</left><top>-28</top><width>326</width><height>326</height><texture border="70" colordiffuse="focus">frames/glow.png</texture><visible>Control.HasFocus(2)</visible></control>
  {img('common/rr24.png', l=30, t=20, w=230, h=230, color='accentsoft')}<control type="image"><left>50</left><top>40</top><width>190</width><height>190</height><texture diffuse="masks/square.png">$INFO[ListItem.Icon]</texture><aspectratio>scale</aspectratio></control></control>{lbl('$INFO[ListItem.Label]', l=0, t=264, w=290, h=44, font='f_bodyB', color='white', align='center')}</focusedlayout>
</control>
<control type="grouplist" id="9001"><left>80</left><top>780</top><width>900</width><height>200</height><itemgap>10</itemgap><onup>2</onup>
 <control type="radiobutton" id="4"><width>900</width><height>80</height><label>$LOCALIZE[20096]</label></control>
 <control type="button" id="5"><width>900</width><height>80</height><label>$LOCALIZE[37014]</label></control>
</control>''', extra='<defaultcontrol always="true">2</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

put('LoginScreen.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
{img('home/logo-big.png', l=460, t=90, w=1000, h=150, aspect='keep')}{img('home/logo-big-dot.png', l=460, t=90, w=1000, h=150, aspect='keep', color='accent')}
{lbl("Who's watching?", l=0, t=260, w=1920, h=90, font='f_h1', color='white', align='center')}
<control type="fixedlist" id="52"><left>160</left><top>420</top><width>1600</width><height>420</height><orientation>horizontal</orientation><focusposition>2</focusposition><movement>2</movement><ondown>20</ondown>
 <itemlayout width="320" height="420"><control type="image"><left>45</left><top>40</top><width>230</width><height>230</height><texture border="32" colordiffuse="panel2">common/rr32.png</texture></control>
  <control type="image"><left>45</left><top>40</top><width>230</width><height>230</height><texture diffuse="masks/square.png">$INFO[ListItem.Icon]</texture><aspectratio>scale</aspectratio></control>
  {lbl('$INFO[ListItem.Label]', l=0, t=296, w=320, h=50, font='f_title', color='muted', align='center')}</itemlayout>
 <focusedlayout width="320" height="420"><control type="group"><animation effect="zoom" start="100" end="110" center="160,155" time="350" tween="back" easing="out">Focus</animation>
  <control type="image"><left>-3</left><top>-8</top><width>326</width><height>326</height><texture border="70" colordiffuse="focus">frames/glow.png</texture></control>
  <control type="image"><left>45</left><top>40</top><width>230</width><height>230</height><texture border="32" colordiffuse="accent">common/rr32.png</texture></control>
  <control type="image"><left>45</left><top>40</top><width>230</width><height>230</height><texture diffuse="masks/square.png">$INFO[ListItem.Icon]</texture><aspectratio>scale</aspectratio></control></control>
  {lbl('$INFO[ListItem.Label]', l=0, t=306, w=320, h=50, font='f_title', color='white', align='center')}
  {lbl('$INFO[ListItem.Label2]', l=0, t=354, w=320, h=34, font='f_tiny', color='dim', align='center')}</focusedlayout>
</control>
<control type="button" id="20"><centerleft>50%</centerleft><top>920</top><width>300</width><height>76</height><label>$LOCALIZE[13016]</label><align>center</align><textoffsetx>0</textoffsetx><onup>52</onup><onclick>ActivateWindow(ShutdownMenu)</onclick>
 <texturefocus border="32" colordiffuse="accent">common/pill.png</texturefocus><texturenofocus border="32" colordiffuse="glass2">common/pill.png</texturenofocus></control>
''', extra='<defaultcontrol always="true">52</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade(600, 300)))

# file browser + media source + addons
def file_list(cid, w, h, l, t):
    return f'''<control type="list" id="{cid}"><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height><onright>60</onright><onleft>9000</onleft><pagecontrol>60</pagecontrol>
 <itemlayout width="{w}" height="76">{img('$INFO[ListItem.Icon]', l=20, t=16, w=44, h=44, aspect='keep', color='muted')}{lbl('$INFO[ListItem.Label]', l=84, t=0, w=w - 300, h=76, font='f_bodyM')}{lbl('$INFO[ListItem.Label2]', l=w - 220, t=0, w=200, h=76, font='f_small', color='dim', align='right')}</itemlayout>
 <focusedlayout width="{w}" height="76"><control type="image"><width>{w}</width><height>76</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus({cid})</visible></control>
  {img('$INFO[ListItem.Icon]', l=20, t=16, w=44, h=44, aspect='keep', color='white')}{lbl('$INFO[ListItem.Label]', l=84, t=0, w=w - 300, h=76, font='f_bodyB', color='white', scroll=True)}{lbl('$INFO[ListItem.Label2]', l=w - 220, t=0, w=200, h=76, font='f_small', color='white', align='right')}</focusedlayout>
</control>'''

put('FileBrowser.xml', window(dialog_frame(1500, 900, close=False, inner=f'''
 {lbl('', l=50, t=30, w=1100, h=50, font='f_h2', color='white', idattr=' id="411"')}
 <control type="label" id="412"><left>50</left><top>84</top><width>1100</width><height>34</height><font>f_mono</font><textcolor>accent3</textcolor></control>
 {file_list(450, 1080, 740, 30, 130).replace('<onleft>9000</onleft>', '<onright>9000</onright>').replace('<onright>60</onright>', '')}
 {file_list(451, 1080, 740, 30, 130).replace('<onleft>9000</onleft>', '<onright>9000</onright>').replace('<onright>60</onright>', '').replace('<control type="list" id="451">', '<control type="list" id="451"><visible>false</visible>')}
 <control type="scrollbar" id="60"><left>1120</left><top>130</top><height>740</height><onleft>450</onleft><onright>9000</onright></control>
 <control type="grouplist" id="9000"><left>1160</left><top>130</top><width>300</width><height>500</height><itemgap>14</itemgap><onleft>450</onleft>
  {dbtn(413, '$LOCALIZE[186]', 300)}{dbtn(414, '$LOCALIZE[222]', 300)}{dbtn(415, '$LOCALIZE[119]', 300)}{dbtn(416, '$LOCALIZE[749]', 300)}
 </control>'''), extra='<defaultcontrol always="true">450</defaultcontrol>', type_='dialog'))

put('DialogMediaSource.xml', window(dialog_frame(1400, 780, close=False, inner=f'''
 {lbl('$LOCALIZE[13406]', l=50, t=34, w=1200, h=50, font='f_h2', color='white', idattr=' id="2"')}
 {lbl('Folders', l=50, t=110, w=900, h=40, font='f_tag', color='accent3')}
 {file_list(10, 920, 380, 30, 156).replace('<onleft>9000</onleft>', '<ondown>12</ondown><onright>9000</onright>').replace('<onright>60</onright>', '')}
 <control type="scrollbar" id="60"><left>960</left><top>156</top><height>380</height><onleft>10</onleft></control>
 {lbl('Name this source', l=50, t=560, w=900, h=40, font='f_tag', color='accent3')}
 <control type="edit" id="12"><left>30</left><top>606</top><width>920</width><height>80</height><onup>10</onup><onright>9001</onright></control>
 <control type="grouplist" id="9000"><left>1020</left><top>156</top><width>330</width><height>380</height><itemgap>14</itemgap><onleft>10</onleft><ondown>9001</ondown>
  {dbtn(11, '$LOCALIZE[1024]', 330)}{dbtn(13, '$LOCALIZE[15019]', 330)}{dbtn(14, '$LOCALIZE[1210]', 330)}
 </control>
 <control type="grouplist" id="9001"><left>1020</left><top>540</top><width>330</width><height>200</height><itemgap>14</itemgap><onleft>12</onleft><onup>9000</onup>
  {dbtn(18, '$LOCALIZE[186]', 330)}{dbtn(19, '$LOCALIZE[222]', 330)}
 </control>'''), extra='<defaultcontrol always="true">10</defaultcontrol>', type_='dialog'))

put('AddonBrowser.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[24001]"/><param name="sub" value="$INFO[Container.FolderName]$INFO[Container.NumItems,  ·  , items]"/></include>
{view_list(50).replace('<onleft>9050</onleft>', '<onleft>9000</onleft>')}
<control type="grouplist" id="9000"><left>-460</left><top>170</top><width>420</width><height>600</height><itemgap>10</itemgap><onright>50</onright>
 <animation effect="slide" start="0,0" end="500,0" time="400" tween="cubic" easing="out" condition="ControlGroup(9000).HasFocus">Conditional</animation>
 <control type="button" id="5"><width>420</width><height>76</height><label>$LOCALIZE[10004]</label></control>
 <control type="button" id="9"><width>420</width><height>76</height><label>$LOCALIZE[24034]</label></control>
 <control type="radiobutton" id="7"><width>420</width><height>76</height><label>$LOCALIZE[25001]</label></control>
 <control type="radiobutton" id="8"><width>420</width><height>76</height><label>$LOCALIZE[24999]</label></control>
</control>''', extra='<defaultcontrol always="true">50</defaultcontrol><views>50</views><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

put('DialogAddonInfo.xml', window(f'''
{img('common/white.png', color='bg')}
<control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><texture background="true" colordiffuse="66FFFFFF">$INFO[ListItem.Art(fanart)]</texture><aspectratio>scale</aspectratio></control>
{img('common/grad-left.png', w=1700, color='F20A0A0A')}
<control type="group"><left>110</left><top>120</top>{RISE(100)}
 <control type="image"><left>0</left><top>0</top><width>260</width><height>260</height><texture diffuse="masks/square.png">$INFO[ListItem.Icon]</texture><aspectratio>keep</aspectratio></control>
 {lbl('Add-on · $INFO[ListItem.AddonType]', l=300, t=10, w=1200, h=34, font='f_tag', color='accent3')}
 <control type="label"><left>300</left><top>50</top><width>1300</width><height>130</height><font>f_h1</font><textcolor>white</textcolor><aligny>center</aligny><label>$INFO[ListItem.AddonName]</label></control>
 {lbl('v$INFO[ListItem.AddonVersion]$INFO[ListItem.AddonCreator,  ·  ]', l=300, t=190, w=1300, h=40, font='f_body', color='muted')}
 {tbox('$INFO[ListItem.AddonSummary][CR][CR]$INFO[ListItem.AddonDescription]', 0, 300, 1300, 380, font='f_small', auto=True)}
 <control type="grouplist" id="9000"><left>0</left><top>720</top><width>1700</width><height>80</height><orientation>horizontal</orientation><itemgap>14</itemgap><ondown>50</ondown>
  {info_btn(12, '$LOCALIZE[518]', 'play', primary=True)}{info_btn(6, '', 'plus')}{info_btn(9, '$LOCALIZE[24020]', 'settings')}{info_btn(8, '$LOCALIZE[24138]', 'update')}{info_btn(7, '', 'eye')}{info_btn(14, '$LOCALIZE[24069]', 'list')}{info_btn(10, '$LOCALIZE[39024]', 'list')}
  <control type="radiobutton" id="13"><width>auto</width><height>72</height><label>$LOCALIZE[21340]</label></control>
 </control>
</control>
<control type="panel" id="50"><left>110</left><top>860</top><width>1700</width><height>200</height><orientation>horizontal</orientation><onup>9000</onup>
 <itemlayout width="356" height="200"><control type="image"><width>336</width><height>189</height><texture diffuse="masks/wide.png">$INFO[ListItem.Thumb]</texture><aspectratio>scale</aspectratio></control></itemlayout>
 <focusedlayout width="356" height="200"><control type="image"><left>-48</left><top>-48</top><width>432</width><height>285</height><texture border="70" colordiffuse="focus">frames/glow.png</texture><visible>Control.HasFocus(50)</visible></control><control type="image"><width>336</width><height>189</height><texture diffuse="masks/wide.png">$INFO[ListItem.Thumb]</texture><aspectratio>scale</aspectratio></control></focusedlayout>
</control>''', extra='<defaultcontrol always="true">9000</defaultcontrol>' + anim_fade(), type_='dialog'))

put('DialogSubtitles.xml', window(dialog_frame(1500, 880, close=True, inner=f'''
 <control type="label" id="100"><left>50</left><top>34</top><width>1100</width><height>50</height><font>f_h2</font><textcolor>white</textcolor></control>
 <control type="image" id="110"><left>1330</left><top>30</top><width>120</width><height>60</height><aspectratio>keep</aspectratio></control>
 <control type="label" id="140"><left>50</left><top>90</top><width>1300</width><height>34</height><font>f_small</font><textcolor>accent3</textcolor></control>
 <control type="list" id="150"><left>30</left><top>140</top><width>380</width><height>700</height><onright>120</onright>
  <itemlayout width="380" height="76">{lbl('$INFO[ListItem.Label]', l=20, w=340, h=76, font='f_bodyM', color='muted')}</itemlayout>
  <focusedlayout width="380" height="76"><control type="image"><width>380</width><height>76</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus(150)</visible></control>{lbl('$INFO[ListItem.Label]', l=20, w=340, h=76, font='f_bodyB', color='white')}</focusedlayout>
 </control>
 <control type="list" id="120"><left>430</left><top>140</top><width>1040</width><height>700</height><onleft>150</onleft><pagecontrol>73</pagecontrol>
  <itemlayout width="1040" height="76">{lbl('$INFO[ListItem.Label]', l=20, w=200, h=76, font='f_small', color='accent3')}{lbl('$INFO[ListItem.Label2]', l=220, w=800, h=76, font='f_smallM')}</itemlayout>
  <focusedlayout width="1040" height="76"><control type="image"><width>1040</width><height>76</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus(120)</visible></control>{lbl('$INFO[ListItem.Label]', l=20, w=200, h=76, font='f_small', color='white')}{lbl('$INFO[ListItem.Label2]', l=220, w=800, h=76, font='f_smallM', color='white', scroll=True)}</focusedlayout>
 </control>
 <control type="scrollbar" id="73"><left>1475</left><top>140</top><height>700</height><onleft>120</onleft></control>
 <control type="grouplist" id="130"><left>30</left><top>850</top><width>1400</width><height>0</height></control>'''), extra='<defaultcontrol always="true">150</defaultcontrol>', type_='dialog'))

put('DialogPlayerProcessInfo.xml', window(f'''
<control type="group"><left>70</left><top>70</top><width>760</width><height>520</height>{POP}
 <control type="image"><width>760</width><height>520</height><texture border="24" colordiffuse="panel">common/rr24.png</texture></control>
 {img('common/white.png', l=40, t=0, w=100, h=4, color='accent')}
 {lbl('Playback info', l=40, t=24, w=680, h=50, font='f_title', color='white')}
 <control type="grouplist"><left>40</left><top>90</top><width>680</width><height>420</height><itemgap>4</itemgap>
  {''.join(lbl(t, w=680, h=46, font='f_smallM') for t in ['Video: $INFO[Player.Process(videodecoder)]$INFO[Player.Process(videohwdecoder), (,)]', 'Resolution: $INFO[Player.Process(videowidth)]×$INFO[Player.Process(videoheight)] @ $INFO[Player.Process(videofps)] fps', 'Pixel format: $INFO[Player.Process(pixformat)]', 'Deinterlace: $INFO[Player.Process(deintmethod)]', 'Audio: $INFO[Player.Process(audiodecoder)] · $INFO[Player.Process(audiochannels)]', 'Sample rate: $INFO[Player.Process(audiosamplerate)] Hz · $INFO[Player.Process(audiobitspersample)] bit', 'Video bitrate: $INFO[VideoPlayer.VideoBitrate] kbps', 'CPU: $INFO[System.CPUUsage]', 'Cache: $INFO[Player.CacheLevel]%'])}
 </control>
</control>''', type_='dialog'))

put('FileManager.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[10003]"/></include>
<control type="label" id="101"><left>80</left><top>150</top><width>860</width><height>40</height><font>f_mono</font><textcolor>accent3</textcolor></control>
<control type="label" id="102"><left>980</left><top>150</top><width>860</width><height>40</height><font>f_mono</font><textcolor>accent3</textcolor></control>
{file_list(20, 860, 840, 70, 200).replace('<onleft>9000</onleft>', '<onright>21</onright>').replace('<onright>60</onright>', '').replace('<pagecontrol>60</pagecontrol>', '<pagecontrol>60</pagecontrol>')}
{file_list(21, 860, 840, 980, 200).replace('<onleft>9000</onleft>', '<onleft>20</onleft>').replace('<onright>60</onright>', '<onright>61</onright>').replace('<pagecontrol>60</pagecontrol>', '<pagecontrol>61</pagecontrol>')}
<control type="scrollbar" id="60"><left>940</left><top>200</top><height>840</height></control>
<control type="scrollbar" id="61"><left>1850</left><top>200</top><height>840</height></control>''', extra='<defaultcontrol always="true">20</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

put('EventLog.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[14111]"/></include>
<control type="fixedlist" id="50"><left>96</left><top>180</top><width>1728</width><height>860</height><focusposition>1</focusposition><onleft>9000</onleft>
 <itemlayout width="1728" height="100">{img('$INFO[ListItem.Icon]', l=10, t=26, w=48, h=48, aspect='keep')}{lbl('$INFO[ListItem.Label]', l=80, t=10, w=1300, h=44, font='f_bodyM')}{lbl('$INFO[ListItem.Label2]', l=80, t=52, w=1300, h=34, font='f_small', color='dim')}{lbl('$INFO[ListItem.Date]', l=1400, t=10, w=320, h=44, font='f_small', color='dim', align='right')}</itemlayout>
 <focusedlayout width="1728" height="100"><control type="image"><width>1728</width><height>96</height><texture border="16" colordiffuse="accentsoft">common/rr16.png</texture></control>{img('$INFO[ListItem.Icon]', l=10, t=26, w=48, h=48, aspect='keep')}{lbl('$INFO[ListItem.Label]', l=80, t=10, w=1300, h=44, font='f_bodyB', color='white')}{lbl('$INFO[ListItem.Label2]', l=80, t=52, w=1300, h=34, font='f_small', color='muted')}{lbl('$INFO[ListItem.Date]', l=1400, t=10, w=320, h=44, font='f_small', color='muted', align='right')}</focusedlayout>
</control>
<control type="grouplist" id="9000"><left>-460</left><top>170</top><width>420</width><height>400</height><itemgap>10</itemgap><onright>50</onright>
 <animation effect="slide" start="0,0" end="500,0" time="400" tween="cubic" condition="ControlGroup(9000).HasFocus">Conditional</animation>
 <control type="togglebutton" id="4"><width>420</width><height>76</height><label/></control>
 <control type="button" id="5"><width>420</width><height>76</height><label/></control>
 <control type="radiobutton" id="22"><width>420</width><height>76</height><label/></control>
</control>''', extra='<defaultcontrol always="true">50</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))

put('Pointer.xml', window(''.join(f'<control type="image" id="{i}"><left>-6</left><top>-4</top><width>40</width><height>40</height><texture>icons/pointer.png</texture></control>' for i in (1, 2, 3, 4))))
put('Startup.xml', window('', extra='<onload>ReplaceWindow($INFO[System.StartupWindow])</onload>'))

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skin_v13.py')).read())

# includes file
put('Includes.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<includes>\n<include file="Defaults.xml"/>\n' + '\n'.join(VARS) + '\n' + '\n'.join(INCLUDES) + '\n</includes>\n')

# --------------------------------------------------------------------------------------------
# smart playlists for home rows
PL = os.path.join(ROOT, 'playlists'); os.makedirs(PL, exist_ok=True)
def xsp(name, type_, rules, order, direction='descending', limit=25):
    r = ''.join(f'<rule field="{f}" operator="{o}"><value>{v}</value></rule>' for f, o, v in rules)
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>\n<smartplaylist type="{type_}"><name>{name}</name><match>all</match>{r}<limit>{limit}</limit><order direction="{direction}">{order}</order></smartplaylist>\n'
open(os.path.join(PL, 'spotlight.xsp'), 'w').write(xsp('Spotlight', 'movies', [('fanart', 'isnot', '')] if False else [], 'random', limit=8))
open(os.path.join(PL, 'inprogress_movies.xsp'), 'w').write(xsp('In progress movies', 'movies', [('inprogress', 'true', '')], 'lastplayed'))
open(os.path.join(PL, 'inprogress_episodes.xsp'), 'w').write(xsp('In progress episodes', 'episodes', [('inprogress', 'true', '')], 'lastplayed'))
open(os.path.join(PL, 'unwatched_movies.xsp'), 'w').write(xsp('Unwatched movies', 'movies', [('playcount', 'is', '0')], 'random'))
open(os.path.join(PL, 'toprated.xsp'), 'w').write(xsp('Top rated', 'movies', [('rating', 'greaterthan', '7.4')], 'rating'))
open(os.path.join(PL, 'shows_recent.xsp'), 'w').write(xsp('Recent shows', 'tvshows', [], 'dateadded'))

# language file (Kodi expects one; labels are mostly literal)
LANG = os.path.join(ROOT, 'language', 'resource.language.en_gb'); os.makedirs(LANG, exist_ok=True)
open(os.path.join(LANG, 'strings.po'), 'w').write('# Afterglow\nmsgid ""\nmsgstr ""\n"Language: en_GB\\n"\n"MIME-Version: 1.0\\n"\n"Content-Type: text/plain; charset=UTF-8\\n"\n"Content-Transfer-Encoding: 8bit\\n"\n\nmsgctxt "#31390"\nmsgid "Default"\nmsgstr ""\n')

# swap $VAR emptiness checks for $EXP (Kodi can't evaluate String.IsEmpty($VAR[..]))
import re as _re
def _fix(body):
    body = _re.sub(r'!String\.IsEmpty\(\$VAR\[(\w+)\]\)', lambda m: f'$EXP[Has{m.group(1)}]', body)
    body = _re.sub(r'String\.IsEmpty\(\$VAR\[(\w+)\]\)', lambda m: f'!$EXP[Has{m.group(1)}]', body)
    return body
for k in list(FILES): FILES[k] = _fix(FILES[k])
FILES['Includes.xml'] = FILES['Includes.xml'].replace('</includes>', ''.join(f'<expression name="{k}">{v}</expression>' for k, v in EXPS.items()) + '</includes>')
missing = set(_re.findall(r'\$EXP\[(\w+)\]', ''.join(FILES.values()))) - set(EXPS)
if missing: print('MISSING EXPRESSIONS', missing)
# Kodi marks the default control focused but swallows the first key press unless the window
# focuses it itself, so every window/dialog explicitly focuses its default (or visible view) on load
def _focus_on_load(body):
    """Lists and panels fill in a moment after the window opens, so Kodi's initial focus lands on an
    empty container and the first remote press is swallowed. Focus the default (or every view;
    hidden ones refuse) again once it has items."""
    head = body.split('<controls>', 1)[0]
    m = _re.search(r'<defaultcontrol[^>]*>(\d+)</defaultcontrol>', head)
    if not m or 'ag_focus' in head:
        return body
    v = _re.search(r'<views>([\d,]+)</views>', head)
    ids = v.group(1).split(',') if v else [m.group(1)]
    containers = [i for i in ids if _re.search(rf'<control type="(?:list|panel|fixedlist|wraplist)" id="{i}"', body)]
    if not containers:
        return body
    acts = ''.join(f'<onload>AlarmClock(ag_focus{i},SetFocus({i}),00:01,silent)</onload>' for i in containers)
    return body.replace(m.group(0), m.group(0) + acts, 1)
for k in list(FILES):
    if k not in ('Includes.xml', 'Font.xml', 'Defaults.xml', 'Home.xml'):
        FILES[k] = _focus_on_load(FILES[k])
# Now playing card: Left from a view lands on the card while something plays,
# Down from the card enters the menu, Up from the top of the menu returns to it.
def _wire_now_card(body):
    if 'id="9049"' not in body:
        return body
    body = body.replace('<onleft>9050</onleft>', '<onleft condition="Player.HasMedia">9049</onleft><onleft condition="!Player.HasMedia">9050</onleft>')
    m = _re.search(r'(<control type="grouplist" id="9050">.*?)(<onright.*?)(<animation|<control)', body, _re.S)
    rights = _re.findall(r'<onright condition="[^"]*">\d+</onright>', m.group(2))
    body = body.replace('<control type="button" id="9049"><left>0</left>', '<control type="button" id="9049"><ondown>9050</ondown>' + ''.join(rights) + '<left>0</left>', 1)
    return body
for k in list(FILES):
    FILES[k] = _wire_now_card(FILES[k])
# write + validate
bad = 0
for name, body in FILES.items():
    path = os.path.join(XML, name)
    with open(path, 'w') as f: f.write(body)
    try: minidom.parseString(body.encode())
    except Exception as e:
        bad += 1; print('XML ERROR', name, e)
print(f'wrote {len(FILES)} xml files, {bad} invalid, gui={GUI}')
