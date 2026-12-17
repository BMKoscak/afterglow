"""Draws Afterglow's resource packs: genre icons, weather icons and the startup splash,
plus the add-on files for those packs and the UI sounds.  Run: python3 kodi/tools/build_packs.py

Every icon is drawn here from lines and circles (white, so the skin can tint it).
"""
import math, os, shutil
import cairocffi as cairo
from PIL import Image

TOOLS = os.path.dirname(os.path.abspath(__file__))
KODI = os.path.dirname(TOOLS)
SKIN = os.path.join(KODI, 'skin.afterglow')
FONTS = os.path.join(SKIN, 'fonts')
AUTHOR = 'Benjamin Koščak'
LICENSE = 'GPL-3.0-or-later'
S = 256  # icon canvas


def canvas(size=S):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    c = cairo.Context(surf)
    c.set_source_rgba(1, 1, 1, 1)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_width(14)
    return surf, c


def save(surf, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    surf.write_to_png(path)


def poly(c, pts, close=True):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    if close: c.close_path()


def circle(c, x, y, r):
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)


def text(c, s, x, y, size, font='InterTight-ExtraBold'):
    c.select_font_face('Inter Tight', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(s)
    c.move_to(x - e.width / 2 - e.x_bearing, y - e.height / 2 - e.y_bearing); c.show_text(s)


# ============================================================================== genre icons
def g_action(c):
    pts = []
    for i in range(16):
        r = 104 if i % 2 == 0 else 52; a = i / 16 * 2 * math.pi - math.pi / 2
        pts.append((128 + r * math.cos(a), 132 + r * math.sin(a)))
    poly(c, pts); c.stroke()
def g_adventure(c):
    circle(c, 128, 128, 96); c.stroke()
    poly(c, [(128, 52), (150, 128), (128, 204), (106, 128)]); c.stroke()
    circle(c, 128, 128, 6); c.fill()
def g_animation(c):
    def sparkle(x, y, r):
        poly(c, [(x, y - r), (x + r * .22, y - r * .22), (x + r, y), (x + r * .22, y + r * .22), (x, y + r), (x - r * .22, y + r * .22), (x - r, y), (x - r * .22, y - r * .22)]); c.stroke()
    sparkle(112, 140, 84); sparkle(196, 66, 34)
def g_comedy(c):
    circle(c, 128, 128, 98); c.stroke()
    circle(c, 94, 108, 9); c.fill(); circle(c, 162, 108, 9); c.fill()
    c.arc(128, 132, 54, .15 * math.pi, .85 * math.pi); c.stroke()
def g_crime(c):
    circle(c, 108, 108, 62); c.stroke()
    c.move_to(152, 152); c.line_to(210, 210); c.set_line_width(22); c.stroke(); c.set_line_width(14)
def g_documentary(c):
    c.rectangle(36, 84, 132, 96); c.stroke()
    poly(c, [(168, 116), (222, 88), (222, 176), (168, 148)]); c.stroke()
    circle(c, 66, 60, 18); c.stroke(); circle(c, 118, 60, 18); c.stroke()
def g_drama(c):
    c.move_to(128, 40); c.curve_to(128, 40, 196, 120, 196, 160); c.arc(128, 160, 68, 0, math.pi); c.curve_to(60, 120, 128, 40, 128, 40); c.stroke()
def g_family(c):
    poly(c, [(40, 120), (128, 46), (216, 120)], close=False); c.stroke()
    poly(c, [(64, 104), (64, 208), (192, 208), (192, 104)], close=False); c.stroke()
    poly(c, [(108, 208), (108, 152), (148, 152), (148, 208)], close=False); c.stroke()
def g_fantasy(c):
    poly(c, [(72, 214), (72, 96), (52, 96), (52, 60), (80, 60), (80, 76), (104, 76), (104, 60), (152, 60), (152, 76), (176, 76), (176, 60), (204, 60), (204, 96), (184, 96), (184, 214)]); c.stroke()
    poly(c, [(112, 214), (112, 160), (144, 160), (144, 214)], close=False); c.stroke()
def g_history(c):
    for x in (84, 128, 172): c.move_to(x, 84); c.line_to(x, 188); c.stroke()
    poly(c, [(44, 84), (128, 40), (212, 84)]); c.stroke(); c.move_to(44, 210); c.line_to(212, 210); c.stroke()
def g_horror(c):
    c.move_to(56, 214); c.line_to(56, 116); c.arc(128, 116, 72, math.pi, 2 * math.pi); c.line_to(200, 214)
    for i, x in enumerate((176, 152, 128, 104, 80)): c.line_to(x, 190 if i % 2 == 0 else 214)
    c.close_path(); c.stroke()
    circle(c, 102, 116, 11); c.fill(); circle(c, 154, 116, 11); c.fill()
def g_music(c):
    c.move_to(150, 188); c.line_to(150, 48); c.curve_to(176, 72, 204, 80, 204, 116); c.stroke()
    circle(c, 116, 188, 34); c.fill()
def g_musical(c):
    c.move_to(96, 178); c.line_to(96, 64); c.line_to(196, 44); c.line_to(196, 158); c.stroke()
    c.move_to(96, 96); c.line_to(196, 76); c.stroke()
    circle(c, 70, 180, 28); c.fill(); circle(c, 170, 160, 28); c.fill()
def g_mystery(c):
    c.arc(128, 96, 50, math.pi, 2.35 * math.pi); c.curve_to(150, 140, 128, 140, 128, 166); c.stroke()
    circle(c, 128, 208, 11); c.fill()
def g_romance(c):
    c.move_to(128, 212); c.curve_to(40, 150, 20, 96, 64, 66); c.curve_to(100, 44, 128, 70, 128, 92)
    c.curve_to(128, 70, 156, 44, 192, 66); c.curve_to(236, 96, 216, 150, 128, 212); c.stroke()
def g_scifi(c):
    circle(c, 128, 128, 58); c.stroke()
    c.save(); c.translate(128, 128); c.rotate(-.35); c.scale(1, .32); c.arc(0, 0, 112, 0, 2 * math.pi); c.restore(); c.stroke()
def g_tvmovie(c):
    c.rectangle(40, 72, 176, 124); c.stroke()
    poly(c, [(96, 40), (128, 72), (160, 40)], close=False); c.stroke(); c.move_to(96, 220); c.line_to(160, 220); c.stroke()
def g_thriller(c):
    poly(c, [(146, 30), (70, 142), (124, 142), (106, 226), (188, 106), (132, 106)]); c.stroke()
def g_war(c):
    for sgn in (1, -1):
        c.move_to(128 - sgn * 84, 44); c.line_to(128 + sgn * 74, 196); c.stroke()
        c.move_to(128 + sgn * 46, 210); c.line_to(128 + sgn * 98, 168); c.stroke()
def g_western(c):
    c.move_to(128, 222); c.line_to(128, 58); c.arc(128, 70, 24, math.pi, 2 * math.pi); c.line_to(152, 160); c.stroke()
    c.move_to(128, 150); c.line_to(80, 150); c.line_to(80, 100); c.stroke()
    c.move_to(152, 124); c.line_to(186, 124); c.line_to(186, 88); c.stroke()
    c.move_to(60, 222); c.line_to(196, 222); c.stroke()
def g_kids(c):
    c.save(); c.translate(128, 100); c.scale(.82, 1); circle(c, 0, 0, 72); c.restore(); c.stroke()
    poly(c, [(118, 172), (138, 172), (128, 188)]); c.stroke(); c.move_to(128, 188); c.curve_to(110, 206, 146, 214, 128, 232); c.stroke()
def g_news(c):
    c.rectangle(44, 52, 168, 152); c.stroke()
    c.rectangle(68, 80, 50, 44); c.fill()
    for y in (90, 114): c.move_to(140, y); c.line_to(188, y); c.stroke()
    for y in (148, 174): c.move_to(68, y); c.line_to(188, y); c.stroke()
def g_reality(c):
    c.move_to(28, 128); c.curve_to(76, 56, 180, 56, 228, 128); c.curve_to(180, 200, 76, 200, 28, 128); c.stroke()
    circle(c, 128, 128, 30); c.fill()
def g_soap(c):
    poly(c, [(36, 56), (164, 56), (164, 136), (86, 136), (56, 164), (56, 136), (36, 136)]); c.stroke()
    poly(c, [(188, 96), (220, 96), (220, 176), (200, 176), (200, 204), (170, 176), (110, 176), (110, 158)], close=False); c.stroke()
def g_talk(c):
    c.move_to(104, 60); c.arc(128, 60, 24, math.pi, 2 * math.pi); c.line_to(152, 124); c.arc(128, 124, 24, 0, math.pi); c.close_path(); c.stroke()
    c.arc(128, 116, 58, .1 * math.pi, .9 * math.pi); c.stroke(); c.move_to(128, 174); c.line_to(128, 214); c.stroke(); c.move_to(92, 214); c.line_to(164, 214); c.stroke()
def g_politics(c):
    c.move_to(64, 226); c.line_to(64, 36); c.stroke()
    poly(c, [(64, 44), (198, 44), (172, 88), (198, 132), (64, 132)], close=False); c.stroke()
def g_biography(c):
    circle(c, 128, 92, 46); c.stroke(); c.move_to(48, 222); c.curve_to(48, 160, 92, 146, 128, 146); c.curve_to(164, 146, 208, 160, 208, 222); c.stroke()
def g_sport(c):
    circle(c, 128, 128, 96); c.stroke()
    c.arc(30, 128, 84, -.42 * math.pi, .42 * math.pi); c.stroke(); c.arc(226, 128, 84, .58 * math.pi, 1.42 * math.pi); c.stroke()

GENRES = {
    'Action': g_action, 'Adventure': g_adventure, 'Action & Adventure': g_action, 'Animation': g_animation, 'Comedy': g_comedy,
    'Crime': g_crime, 'Documentary': g_documentary, 'Drama': g_drama, 'Family': g_family, 'Fantasy': g_fantasy,
    'History': g_history, 'Horror': g_horror, 'Music': g_music, 'Musical': g_musical, 'Mystery': g_mystery,
    'Romance': g_romance, 'Science Fiction': g_scifi, 'Sci-Fi & Fantasy': g_scifi, 'TV Movie': g_tvmovie, 'Thriller': g_thriller,
    'War': g_war, 'War & Politics': g_politics, 'Western': g_western, 'Kids': g_kids, 'News': g_news, 'Reality': g_reality,
    'Soap': g_soap, 'Talk': g_talk, 'Biography': g_biography, 'Sport': g_sport, 'Suspense': g_thriller, 'Sci-Fi': g_scifi,
}


# ============================================================================== weather icons
def sun(c, x, y, r, rays=True):
    circle(c, x, y, r); c.stroke()
    if rays:
        for i in range(8):
            a = i / 8 * 2 * math.pi
            c.move_to(x + (r + 16) * math.cos(a), y + (r + 16) * math.sin(a)); c.line_to(x + (r + 34) * math.cos(a), y + (r + 34) * math.sin(a)); c.stroke()
def moon(c, x, y, r):
    c.arc(x, y, r, .35 * math.pi, 1.65 * math.pi)
    c.arc_negative(x + r * .55, y - r * .25, r * .8, 1.45 * math.pi, .7 * math.pi); c.close_path(); c.stroke()
def cloud(c, x, y, w, erase=True):
    """cloud centred at x, bottom at y, width w"""
    h = w * .5
    path = lambda: (c.move_to(x - w / 2, y), c.arc(x - w * .28, y - h * .35, h * .35, math.pi / 2, 1.5 * math.pi),
                    c.arc(x, y - h * .55, h * .55, math.pi, 2 * math.pi), c.arc(x + w * .3, y - h * .32, h * .32, 1.5 * math.pi, .5 * math.pi), c.close_path())
    if erase:
        c.save(); path(); c.set_operator(cairo.OPERATOR_CLEAR); c.fill_preserve(); c.restore()
        c.new_path()
    path(); c.stroke()
def drops(c, xs, y0, length=30, slant=10):
    for x in xs: c.move_to(x, y0); c.line_to(x - slant, y0 + length); c.stroke()
def flakes(c, pts, r=13):
    c.save(); c.set_line_width(8)
    for x, y in pts:
        for a in (0, math.pi / 3, 2 * math.pi / 3):
            c.move_to(x - r * math.cos(a), y - r * math.sin(a)); c.line_to(x + r * math.cos(a), y + r * math.sin(a)); c.stroke()
    c.restore()
def dots(c, pts):
    for x, y in pts: circle(c, x, y, 8); c.fill()
def bolt(c, x, y, s=1.0):
    poly(c, [(x + 10 * s, y), (x - 18 * s, y + 46 * s), (x + 4 * s, y + 46 * s), (x - 10 * s, y + 86 * s), (x + 26 * s, y + 34 * s), (x + 2 * s, y + 34 * s)]); c.stroke()
def lines(c, ys, x0=50, x1=206):
    for i, y in enumerate(ys):
        c.move_to(x0 + (i % 2) * 20, y); c.line_to(x1 - ((i + 1) % 2) * 20, y); c.stroke()
def wind(c, y0=80):
    for i, (y, l) in enumerate([(y0, 150), (y0 + 48, 120), (y0 + 96, 90)]):
        c.move_to(40, y); c.line_to(40 + l, y); c.arc(40 + l, y - 18, 18, .5 * math.pi, -.5 * math.pi * (1 if i != 1 else -1) - 0 * math.pi); c.stroke()

def w_clear_day(c): sun(c, 128, 128, 50)
def w_clear_night(c): moon(c, 128, 128, 74)
def w_partly_day(c): sun(c, 96, 96, 36); cloud(c, 148, 196, 150)
def w_partly_night(c): moon(c, 92, 96, 50); cloud(c, 148, 196, 150)
def w_cloudy(c): cloud(c, 160, 150, 120); cloud(c, 112, 200, 170)
def w_rain(c): cloud(c, 128, 150, 180); drops(c, (90, 130, 170), 178)
def w_showers_day(c): sun(c, 88, 80, 30); cloud(c, 140, 156, 170); drops(c, (106, 146, 186), 184)
def w_drizzle(c): cloud(c, 128, 150, 180); drops(c, (96, 128, 160, 192), 180, 16, 4)
def w_snow(c): cloud(c, 128, 146, 180); flakes(c, [(90, 190), (128, 214), (166, 190)])
def w_heavy_snow(c): cloud(c, 128, 136, 180); flakes(c, [(80, 176), (128, 176), (176, 176), (104, 218), (152, 218)])
def w_sleet(c): cloud(c, 128, 146, 180); drops(c, (90, 168), 176); flakes(c, [(132, 206)])
def w_hail(c): cloud(c, 128, 146, 180); dots(c, [(92, 186), (128, 210), (164, 186)])
def w_storm(c): cloud(c, 128, 140, 180); bolt(c, 128, 150, 1.05)
def w_storm_day(c): sun(c, 86, 78, 30); cloud(c, 140, 146, 170); bolt(c, 146, 156, .95)
def w_fog(c): cloud(c, 128, 120, 170); lines(c, (160, 192, 224))
def w_haze(c): sun(c, 128, 102, 40, rays=False); lines(c, (172, 204, 232))
def w_wind(c): wind(c)
def w_tornado(c):
    for i, (y, w) in enumerate([(56, 180), (92, 140), (128, 104), (164, 72), (200, 44)]):
        x = 128 + (i - 2) * 8; c.move_to(x - w / 2, y); c.line_to(x + w / 2, y); c.stroke()
def w_hot(c):
    c.move_to(110, 50); c.arc(128, 50, 18, math.pi, 2 * math.pi); c.line_to(146, 156); c.arc(128, 186, 34, -.3 * math.pi, 1.3 * math.pi); c.close_path(); c.stroke()
    circle(c, 128, 186, 16); c.fill(); c.move_to(128, 110); c.line_to(128, 176); c.stroke(); sun(c, 206, 64, 14, rays=False)
def w_cold(c):
    c.move_to(110, 50); c.arc(128, 50, 18, math.pi, 2 * math.pi); c.line_to(146, 156); c.arc(128, 186, 34, -.3 * math.pi, 1.3 * math.pi); c.close_path(); c.stroke()
    circle(c, 128, 186, 16); c.fill(); flakes(c, [(204, 72)], 18)
def w_na(c):
    c.set_line_width(12); circle(c, 128, 128, 88); c.stroke(); c.move_to(92, 128); c.line_to(164, 128); c.stroke()

WEATHER = {  # Kodi weather codes (0-47) -> drawing
    0: w_tornado, 1: w_storm, 2: w_tornado, 3: w_storm, 4: w_storm, 5: w_sleet, 6: w_sleet, 7: w_sleet, 8: w_drizzle, 9: w_drizzle,
    10: w_sleet, 11: w_rain, 12: w_rain, 13: w_snow, 14: w_snow, 15: w_heavy_snow, 16: w_snow, 17: w_hail, 18: w_sleet, 19: w_haze,
    20: w_fog, 21: w_haze, 22: w_haze, 23: w_wind, 24: w_wind, 25: w_cold, 26: w_cloudy, 27: w_partly_night, 28: w_partly_day,
    29: w_partly_night, 30: w_partly_day, 31: w_clear_night, 32: w_clear_day, 33: w_clear_night, 34: w_clear_day, 35: w_hail,
    36: w_hot, 37: w_storm_day, 38: w_storm_day, 39: w_storm_day, 40: w_showers_day, 41: w_heavy_snow, 42: w_snow, 43: w_heavy_snow,
    44: w_partly_day, 45: w_storm, 46: w_snow, 47: w_storm_day, 'na': w_na,
}


# ============================================================================== add-on files
def addon_xml(aid, name, version, point, summary, description, extra='', icon='icon.png'):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<addon id="{aid}" name="{name}" version="{version}" provider-name="{AUTHOR}">
  <requires>
    <import addon="kodi.resource" version="1.0.0"/>
  </requires>
  {point}
  <extension point="xbmc.addon.metadata">
    <summary lang="en_GB">{summary}</summary>
    <description lang="en_GB">{description}</description>
    <platform>all</platform>
    <license>{LICENSE}</license>
    <website>https://thebenn.me/afterglow/</website>
    <source>https://github.com/BMKoscak/afterglow</source>{extra}
    <assets>
      <icon>{icon}</icon>
    </assets>
  </extension>
</addon>
'''


def pack_icon(path, draw, tint=(255, 106, 61), label=None):
    """512px add-on icon: near-black tile with one glyph in the accent colour"""
    surf, c = canvas(S)
    draw(c)
    glyph = Image.frombuffer('RGBA', (S, S), bytes(surf.get_data()), 'raw', 'BGRA', 0, 1).copy()
    r, g, b, a = glyph.split()
    tinted = Image.merge('RGBA', (r.point(lambda v: tint[0]), g.point(lambda v: tint[1]), b.point(lambda v: tint[2]), a))
    tile = Image.new('RGBA', (512, 512), (10, 10, 10, 255))
    tile.alpha_composite(tinted.resize((300, 300), Image.LANCZOS), (106, 106))
    tile.convert('RGB').save(path)


def main():
    # genre icons
    g = os.path.join(KODI, 'resource.images.moviegenreicons.afterglow')
    shutil.rmtree(os.path.join(g, 'resources'), ignore_errors=True)
    for name, fn in GENRES.items():
        surf, c = canvas(); fn(c); save(surf, os.path.join(g, 'resources', f'{name}.png'))
    open(os.path.join(g, 'addon.xml'), 'w').write(addon_xml(
        'resource.images.moviegenreicons.afterglow', 'Afterglow · Genre icons', '1.0.0', '<extension point="kodi.resource.images" compile="false" type="moviegenreicons"/>',
        'Line-drawn genre icons in the Afterglow Late Show style',
        f'{len(GENRES)} white line icons for film and TV genres (TMDB names), drawn for the Afterglow skin. White so any skin can tint them.'))
    pack_icon(os.path.join(g, 'icon.png'), g_scifi)

    # weather icons
    w = os.path.join(KODI, 'resource.images.weathericons.afterglow')
    shutil.rmtree(os.path.join(w, 'resources'), ignore_errors=True)
    for code, fn in WEATHER.items():
        surf, c = canvas(); fn(c); save(surf, os.path.join(w, 'resources', f'{code}.png'))
    open(os.path.join(w, 'addon.xml'), 'w').write(addon_xml(
        'resource.images.weathericons.afterglow', 'Afterglow · Weather icons', '1.0.0', '<extension point="kodi.resource.images" compile="false" type="weather"/>',
        'Line-drawn weather icons in the Afterglow Late Show style',
        'A full set of Kodi weather icons (codes 0-47 and n/a), drawn as thin white lines to match the Afterglow skin.'))
    pack_icon(os.path.join(w, 'icon.png'), w_partly_day)

    # UI sounds add-on shell (the wav files come from build_sounds.py)
    u = os.path.join(KODI, 'resource.uisounds.afterglow')
    open(os.path.join(u, 'addon.xml'), 'w').write(addon_xml(
        'resource.uisounds.afterglow', 'Afterglow · Late Show sounds', '1.0.0', '<extension point="kodi.resource.uisounds"/>',
        'Cinema and vinyl UI sounds for Kodi, made for the Afterglow skin',
        'Projector ticks when you move, a needle drop when you select, a velvet swish on back, an intermission chime for notifications and a projector spin-up when Kodi starts. Every sound is synthesized from scratch.'))
    pack_icon(os.path.join(u, 'icon.png'), g_music)

    # splash shown while Kodi loads (installed into special://home/media by the skin helper)
    sp = Image.new('RGB', (1920, 1080), (10, 10, 10))
    logo = Image.open(os.path.join(SKIN, 'media', 'home', 'logo-big.png')).convert('RGBA')
    dot = Image.open(os.path.join(SKIN, 'media', 'home', 'logo-big-dot.png')).convert('RGBA')
    scale = 900 / logo.width
    logo = logo.resize((900, round(logo.height * scale)), Image.LANCZOS); dot = dot.resize(logo.size, Image.LANCZOS)
    r, g_, b, a = dot.split(); dot = Image.merge('RGBA', (r.point(lambda v: 255), g_.point(lambda v: 106), b.point(lambda v: 61), a))
    pos = ((1920 - logo.width) // 2, (1080 - logo.height) // 2 - 30)
    sp = sp.convert('RGBA'); sp.alpha_composite(logo, pos); sp.alpha_composite(dot, pos)
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(sp); f = ImageFont.truetype(os.path.join(FONTS, 'JetBrainsMono-Medium.ttf'), 26)
    t = 'L A T E   S H O W   ·   N O W   L O A D I N G'
    tw = d.textlength(t, font=f); d.text(((1920 - tw) / 2, pos[1] + logo.height + 40), t, font=f, fill=(127, 123, 116))
    sp.convert('RGB').save(os.path.join(KODI, 'screensaver.afterglow', 'resources', 'splash.jpg'), quality=92)
    print(f'genres {len(GENRES)}, weather {len(WEATHER)}, splash, add-on shells')


if __name__ == '__main__':
    main()
