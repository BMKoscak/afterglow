"""Generates every texture for skin.afterglow into media/ (white-based where possible so colours stay themeable)."""
import os, re, math, shutil
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import cairosvg

ROOT = os.path.join(os.path.dirname(__file__), '..', 'skin.afterglow')
MEDIA = os.path.join(ROOT, 'media')
os.makedirs(MEDIA, exist_ok=True)
for sub in ['common', 'icons', 'masks', 'frames', 'osd', 'home']:
    os.makedirs(os.path.join(MEDIA, sub), exist_ok=True)

def save(img, rel):
    img.save(os.path.join(MEDIA, rel))

# ---------- solids ----------
save(Image.new('RGBA', (4, 4), (255, 255, 255, 255)), 'common/white.png')
save(Image.new('RGBA', (4, 4), (0, 0, 0, 255)), 'common/black.png')

def rrect(w, h, r, fill=(255, 255, 255, 255), ss=4):
    big = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=r * ss, fill=fill)
    return big.resize((w, h), Image.LANCZOS)

# rounded fills (use with border = radius)
for r in [8, 12, 16, 24, 32]:
    save(rrect(r * 2 + 8, r * 2 + 8, r), f'common/rr{r}.png')
save(rrect(64, 64, 32), 'common/pill.png')
c = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); big = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
ImageDraw.Draw(big).ellipse([0, 0, 1023, 1023], fill=(255, 255, 255, 255)); save(big.resize((256, 256), Image.LANCZOS), 'common/circle.png')

# rounded outline (stroke) for ghost buttons
def rstroke(w, h, r, t, ss=4):
    big = Image.new('RGBA', (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle([t * ss // 2, t * ss // 2, w * ss - 1 - t * ss // 2, h * ss - 1 - t * ss // 2], radius=r * ss, outline=(255, 255, 255, 255), width=t * ss)
    return big.resize((w, h), Image.LANCZOS)
save(rstroke(72, 72, 16, 2), 'common/rr16-stroke.png')
save(rstroke(72, 72, 32, 2), 'common/pill-stroke.png')
big = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); ImageDraw.Draw(big).ellipse([16, 16, 1007, 1007], outline=(255, 255, 255, 255), width=24)
save(big.resize((256, 256), Image.LANCZOS), 'common/circle-stroke.png')

# masks for rounded artwork (diffuse)
for name, (w, h, r) in {'poster': (200, 300, 18), 'wide': (320, 180, 16), 'square': (240, 240, 18), 'big': (400, 600, 24), 'thumb': (120, 120, 12)}.items():
    save(rrect(w, h, r), f'masks/{name}.png')

# focus frame: a crisp white ring sitting a few px outside the artwork (Late Show: no glow).
# Same 256px geometry as before (art edge at pad 48) so every layout keeps its offsets.
def ring_frame(size=256, pad=48, r=14, stroke=4, gap=6):
    big = Image.new('RGBA', (size * 4, size * 4), (0, 0, 0, 0))
    o = (pad - gap - stroke) * 4
    ImageDraw.Draw(big).rounded_rectangle([o, o, size * 4 - o, size * 4 - o], radius=(r + gap) * 4, outline=(255, 255, 255, 255), width=stroke * 4)
    return big.resize((size, size), Image.LANCZOS)
save(ring_frame(), 'frames/glow.png')            # border 70
save(ring_frame(r=120), 'frames/glow-round.png')
tg = Image.new('RGBA', (64 * 4, 36 * 4), (255, 255, 255, 255)); tgd = ImageDraw.Draw(tg)
tgd.ellipse([-8 * 4, 10 * 4, 8 * 4, 26 * 4], fill=(0, 0, 0, 0)); tgd.ellipse([56 * 4, 10 * 4, 72 * 4, 26 * 4], fill=(0, 0, 0, 0))
save(tg.resize((64, 36), Image.LANCZOS), 'common/tag.png')
# soft drop shadow
sh = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([48, 48, 208, 208], radius=24, fill=(0, 0, 0, 255))
save(sh.filter(ImageFilter.GaussianBlur(18)), 'frames/shadow.png')

# gradients
def vgrad(h, a0, a1, w=4):
    img = Image.new('RGBA', (w, h))
    for y in range(h):
        a = int(a0 + (a1 - a0) * (y / (h - 1)))
        for x in range(w): img.putpixel((x, y), (255, 255, 255, a))
    return img
def hgrad(w, a0, a1, h=4, ease=1.0):
    img = Image.new('RGBA', (w, h))
    for x in range(w):
        t = (x / (w - 1)) ** ease
        a = int(a0 + (a1 - a0) * t)
        for y in range(h): img.putpixel((x, y), (255, 255, 255, a))
    return img
save(vgrad(512, 0, 255), 'common/grad-down.png')     # transparent top -> opaque bottom
save(vgrad(512, 255, 0), 'common/grad-up.png')
save(hgrad(1024, 255, 0, ease=0.8), 'common/grad-left.png')   # opaque left -> transparent right
save(hgrad(1024, 0, 255), 'common/grad-right.png')            # transparent -> opaque (for 2nd colour of neon bars)

# radial orb + vignette
orb = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
for r in range(256, 0, -1):
    a = int(255 * (1 - r / 256) ** 2.2)
    ImageDraw.Draw(orb).ellipse([256 - r, 256 - r, 256 + r, 256 + r], fill=(255, 255, 255, a))
save(orb, 'common/orb.png')
vig = Image.new('L', (960, 540), 0)
for y in range(540):
    for x in range(0, 960, 2):
        d = math.hypot((x - 480) / 480, (y - 270) / 270) / 1.42
        v = int(255 * max(0, (d - 0.35) / 0.65) ** 1.6)
        vig.putpixel((x, y), v); vig.putpixel((min(959, x + 1), y), v)
v = Image.new('RGBA', (960, 540), (0, 0, 0, 0)); v.putalpha(vig); save(v, 'common/vignette.png')

# film grain tile
import random
random.seed(4)
g = Image.new('RGBA', (256, 256))
for y in range(256):
    for x in range(256):
        n = random.randint(0, 255); g.putpixel((x, y), (n, n, n, 18))
save(g, 'common/grain.png')

# vinyl disc with grooves (cover goes in the middle)
S = 1024
disc = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(disc)
d.ellipse([0, 0, S - 1, S - 1], fill=(14, 12, 20, 255))
for r in range(500, 250, -7):
    shade = 26 + (r % 21)
    d.ellipse([S // 2 - r, S // 2 - r, S // 2 + r, S // 2 + r], outline=(shade, shade, shade + 8, 255), width=2)
hl = Image.new('RGBA', (S, S), (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
hd.pieslice([0, 0, S - 1, S - 1], 200, 240, fill=(255, 255, 255, 34)); hd.pieslice([0, 0, S - 1, S - 1], 20, 60, fill=(255, 255, 255, 34))
disc = Image.alpha_composite(disc, hl.filter(ImageFilter.GaussianBlur(30)))
mask = Image.new('L', (S, S), 0); ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
disc.putalpha(Image.composite(disc.split()[3], Image.new('L', (S, S), 0), mask))
save(disc.resize((512, 512), Image.LANCZOS), 'osd/vinyl.png')
# hole
hole = Image.new('RGBA', (128, 128), (0, 0, 0, 0)); ImageDraw.Draw(hole).ellipse([0, 0, 127, 127], fill=(7, 6, 11, 255)); ImageDraw.Draw(hole).ellipse([4, 4, 123, 123], outline=(255, 255, 255, 60), width=3)
save(hole, 'osd/hole.png')
# circular cover mask
save(big.resize((256, 256), Image.LANCZOS) if False else Image.open(os.path.join(MEDIA, 'common/circle.png')), 'masks/circle.png')
# glowing ring (white, tinted by colordiffuse)
def ring(size, radius, width, blur):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    g = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([size / 2 - radius, size / 2 - radius, size / 2 + radius, size / 2 + radius], outline=(255, 255, 255, 255), width=width * 4)
    img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).ellipse([size / 2 - radius, size / 2 - radius, size / 2 + radius, size / 2 + radius], outline=(255, 255, 255, 255), width=width)
    return img
save(ring(512, 220, 3, 12), 'osd/ring.png')
# dashed tick ring (equalizer-like)
tick = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); td = ImageDraw.Draw(tick)
for i in range(120):
    a = i / 120 * 2 * math.pi
    l = 18 + (math.sin(i * 0.7) * 0.5 + 0.5) * 40 + (i % 5 == 0) * 20
    r0 = 430
    td.line([512 + math.cos(a) * r0, 512 + math.sin(a) * r0, 512 + math.cos(a) * (r0 + l), 512 + math.sin(a) * (r0 + l)], fill=(255, 255, 255, 255), width=6)
save(tick.resize((512, 512), Image.LANCZOS), 'osd/ticks.png')
# spinner arc
sp = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
ImageDraw.Draw(sp).arc([40, 40, 984, 984], 0, 270, fill=(255, 255, 255, 255), width=56)
save(sp.resize((128, 128), Image.LANCZOS), 'common/spinner.png')

# ---------- wordmark: "afterglow" + accent dot (dot is its own texture so it follows the colour theme) ----------
FONTS_DIR = os.path.join(ROOT, 'fonts')  # Inter Tight + JetBrains Mono static TTFs (OFL)
FONT = os.path.join(FONTS_DIR, 'InterTight-ExtraBold.ttf')
DESKTOP = os.path.join(os.path.dirname(__file__), '..', '..', 'desktop')
def wordmark(size, path_text, path_dot, pad=10):
    f = ImageFont.truetype(FONT, size)
    tw = f.getbbox('afterglow')[2]; dw = f.getbbox('.')[2]
    W, H = tw + dw + pad * 2, int(size * 1.3)
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(t).text((pad, int(size * .05)), 'afterglow', font=f, fill=(242, 240, 236, 255))
    d = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(d).text((pad + tw + int(size * .02), int(size * .05)), '.', font=f, fill=(255, 255, 255, 255))
    t.save(path_text); d.save(path_dot)
    return W, H
print('logo', wordmark(64, os.path.join(MEDIA, 'home/logo.png'), os.path.join(MEDIA, 'home/logo-dot.png')))
print('logo-big', wordmark(200, os.path.join(MEDIA, 'home/logo-big.png'), os.path.join(MEDIA, 'home/logo-big-dot.png')))
save(Image.new('RGBA', (4, 4), (0, 0, 0, 0)), 'home/mark.png')

# app icon (shared with the desktop app): near-black tile, "a" + ember dot
def app_icon(S=1024):
    ic = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    m = Image.new('L', (S * 2, S * 2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, S * 2 - 1, S * 2 - 1], radius=int(S * .46), fill=255)
    tile = Image.new('RGBA', (S, S), (17, 17, 16, 255)); ic.paste(tile, (0, 0), m.resize((S, S), Image.LANCZOS))
    f = ImageFont.truetype(FONT, int(S * .62)); d = ImageDraw.Draw(ic)
    bb = f.getbbox('a'); aw = bb[2] - bb[0]; dw = f.getbbox('.')[2]
    x0 = (S - aw - dw) // 2 - bb[0]; y0 = int(S * .5) - (bb[1] + bb[3]) // 2
    d.text((x0, y0), 'a', font=f, fill=(242, 240, 236, 255)); d.text((x0 + aw + int(S * .015), y0), '.', font=f, fill=(255, 106, 61, 255))
    return ic
icon_img = app_icon()
icon_img.save(os.path.join(DESKTOP, 'build', 'icon.png')); icon_img.resize((256, 256), Image.LANCZOS).save(os.path.join(DESKTOP, 'src', 'renderer', 'icon.png'))

# ---------- icons from SVG paths (reuse the desktop app sprite) ----------
html = open(os.path.join(DESKTOP, 'src', 'renderer', 'index.html')).read()
for m in re.finditer(r'<symbol id="(i-[\w-]+|av-[\w-]+)" viewBox="([^"]+)">(.*?)</symbol>', html, re.S):
    sid, vb, body = m.groups()
    body = body.replace('var(--a1)', '#fff').replace('currentColor', '#ffffff')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="128" height="128" color="#ffffff" fill="none">{body}</svg>'
    out = os.path.join(MEDIA, 'icons', sid.replace('i-', '') + '.png')
    try: cairosvg.svg2png(bytestring=svg.encode(), write_to=out, output_width=128, output_height=128)
    except Exception as e: print('icon fail', sid, e)
# extra icons
extra = {
  'power': '<path d="M12 3v8M6.3 6.3a8 8 0 1 0 11.4 0" stroke="#fff" stroke-width="2.2" stroke-linecap="round" fill="none"/>',
  'star-outline': '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.9l-5.2 2.8 1-5.9-4.3-4.1 5.9-.8z" stroke="#fff" stroke-width="1.8" fill="none"/>',
  'stop': '<rect x="6" y="6" width="12" height="12" rx="2" fill="#fff"/>',
  'audio': '<path d="M3 10v4M7 7v10M11 4v16M15 8v8M19 10v4" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>',
  'video': '<rect x="3" y="5" width="18" height="14" rx="3" stroke="#fff" stroke-width="2" fill="none"/><path d="M10 9l5 3-5 3z" fill="#fff"/>',
  'bookmark': '<path d="M6 4h12v16l-6-4-6 4z" stroke="#fff" stroke-width="2" stroke-linejoin="round" fill="none"/>',
  'clock': '<circle cx="12" cy="12" r="9" stroke="#fff" stroke-width="2" fill="none"/><path d="M12 7v5l3 2" stroke="#fff" stroke-width="2" stroke-linecap="round" fill="none"/>',
  'mv': '<rect x="3" y="5" width="18" height="14" rx="3" stroke="#fff" stroke-width="2" fill="none"/><path d="M11 9v6M11 9l4-1v5" stroke="#fff" stroke-width="1.8" stroke-linecap="round" fill="none"/><circle cx="10" cy="15" r="1.6" fill="#fff"/><circle cx="14" cy="13.4" r="1.6" fill="#fff"/>',
  'home': '<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z" stroke="#fff" stroke-width="2" stroke-linejoin="round" fill="none"/>',
  'fav': '<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.2a4.3 4.3 0 0 1 7.5 2.6C19.5 15.4 12 20 12 20z" stroke="#fff" stroke-width="2" fill="none"/>',
  'addon': '<path d="M10 3h4v4h3a2 2 0 0 1 2 2v3h-4v4h4v3a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-3h4v-4H5V9a2 2 0 0 1 2-2h3z" stroke="#fff" stroke-width="1.8" stroke-linejoin="round" fill="none"/>',
  'update': '<path d="M20 12a8 8 0 1 1-2.3-5.6M20 4v4.5h-4.5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
  'sort': '<path d="M7 4v16M3 16l4 4 4-4M17 20V4M13 8l4-4 4 4" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
  'eye': '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" stroke="#fff" stroke-width="2" fill="none"/><circle cx="12" cy="12" r="3" fill="#fff"/>',
  'grid': '<rect x="3" y="3" width="7" height="7" rx="1.5" stroke="#fff" stroke-width="2" fill="none"/><rect x="14" y="3" width="7" height="7" rx="1.5" stroke="#fff" stroke-width="2" fill="none"/><rect x="3" y="14" width="7" height="7" rx="1.5" stroke="#fff" stroke-width="2" fill="none"/><rect x="14" y="14" width="7" height="7" rx="1.5" stroke="#fff" stroke-width="2" fill="none"/>',
  'filter': '<path d="M3 5h18l-7 8v6l-4 2v-8z" stroke="#fff" stroke-width="2" stroke-linejoin="round" fill="none"/>',
  'party': '<path d="M5 20l4-12 7 7z" stroke="#fff" stroke-width="2" stroke-linejoin="round" fill="none"/><path d="M14 4l1 2M19 6l-2 1M20 11l-2-.5M11 3l.5 2" stroke="#fff" stroke-width="2" stroke-linecap="round"/>',
  'pointer': '<path d="M5 3l14 8-6 1.5L10 19z" fill="#fff" stroke="#000" stroke-width="1"/>',
}
for name, body in extra.items():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="128" height="128">{body}</svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(MEDIA, 'icons', name + '.png'), output_width=128, output_height=128)

# addon icon + fanart
os.makedirs(os.path.join(ROOT, 'resources'), exist_ok=True)
icon_img.resize((512, 512), Image.LANCZOS).save(os.path.join(ROOT, 'resources', 'icon.png'))
fan = Image.new('RGBA', (1920, 1080), (10, 10, 10, 255))
lg = Image.open(os.path.join(MEDIA, 'home/logo-big.png')); dt = Image.open(os.path.join(MEDIA, 'home/logo-big-dot.png'))
dt = Image.composite(Image.new('RGBA', dt.size, (255, 106, 61, 255)), Image.new('RGBA', dt.size, (0, 0, 0, 0)), dt.split()[3])
pos = ((1920 - lg.width) // 2, (1080 - lg.height) // 2 - 30)
fan.alpha_composite(lg, pos); fan.alpha_composite(dt, pos)
ImageDraw.Draw(fan).rectangle([pos[0] + 10, pos[1] + lg.height + 30, pos[0] + lg.width - 10, pos[1] + lg.height + 32], fill=(255, 106, 61, 255))
fan.convert('RGB').save(os.path.join(ROOT, 'resources', 'fanart.jpg'), quality=90)
# screenshot-friendly default backdrop
Image.new('RGB', (64, 36), (10, 10, 10)).save(os.path.join(MEDIA, 'common', 'ambient.jpg'), quality=95)

# fonts
# fonts live in skin.afterglow/fonts already (static instances cut from the Inter Tight / JetBrains Mono variable fonts)
print('textures done:', sum(len(fs) for _, _, fs in os.walk(MEDIA)), 'files')

# ---------- control textures ----------
def toggle(on):
    W, H, ss = 96, 52, 4
    img = Image.new('RGBA', (W * ss, H * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    # "on" is a white pill with the knob punched out, so colordiffuse="accent" follows the colour theme
    d.rounded_rectangle([8, 8, W * ss - 9, H * ss - 9], radius=H * ss // 2 - 8, fill=(255, 255, 255, 255) if on else (36, 35, 33, 255))
    if on: d.ellipse([W * ss - H * ss + 22, 22, W * ss - 22, H * ss - 22], fill=(0, 0, 0, 0))
    else: d.ellipse([22, 22, H * ss - 22, H * ss - 22], fill=(166, 162, 155, 255))
    return img.resize((W, H), Image.LANCZOS)
save(toggle(True), 'common/toggle-on.png'); save(toggle(False), 'common/toggle-off.png')
ul = Image.new('RGBA', (32, 64), (0, 0, 0, 0)); ImageDraw.Draw(ul).rounded_rectangle([4, 58, 27, 63], radius=2, fill=(255, 255, 255, 255))
save(ul, 'common/underline.png')
# glow bar for progress (soft)
gb = Image.new('RGBA', (64, 32), (0, 0, 0, 0)); ImageDraw.Draw(gb).rounded_rectangle([8, 12, 55, 19], radius=3, fill=(255, 255, 255, 255))
save(gb, 'common/barglow.png')
nb = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); ImageDraw.Draw(nb).ellipse([72, 72, 184, 184], fill=(255, 255, 255, 255))
nib = nb.resize((64, 64), Image.LANCZOS)
save(nib, 'common/nib.png')

# big record (grooves) + tonearm
S = 1600
rec = Image.new('RGBA', (S, S), (0, 0, 0, 0)); rd = ImageDraw.Draw(rec)
rd.ellipse([0, 0, S - 1, S - 1], fill=(18, 18, 18, 255))
for r in range(S // 2 - 14, int(S * .2), -5):
    c = 20 + (r // 5) % 3 * 3
    rd.ellipse([S // 2 - r, S // 2 - r, S // 2 + r, S // 2 + r], outline=(c, c, c, 255), width=2)
rd.ellipse([S // 2 - int(S * .2), S // 2 - int(S * .2), S // 2 + int(S * .2), S // 2 + int(S * .2)], fill=(26, 25, 24, 255))
hl = Image.new('RGBA', (S, S), (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
hd.pieslice([0, 0, S - 1, S - 1], 205, 228, fill=(255, 255, 255, 20)); hd.pieslice([0, 0, S - 1, S - 1], 25, 48, fill=(255, 255, 255, 14))
rec = Image.alpha_composite(rec, hl.filter(ImageFilter.GaussianBlur(24)))
mk = Image.new('L', (S, S), 0); ImageDraw.Draw(mk).ellipse([0, 0, S - 1, S - 1], fill=255); rec.putalpha(Image.composite(rec.split()[3], Image.new('L', (S, S), 0), mk))
save(rec.resize((1024, 1024), Image.LANCZOS), 'osd/record.png')
svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="800" height="600"><circle cx="360" cy="40" r="30" fill="#232220"/><circle cx="360" cy="40" r="10" fill="#3A3835"/><path d="M360 40 L176 222 L124 258" stroke="#CFCBC4" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="100" y="246" width="40" height="24" rx="4" fill="#F2F0EC" transform="rotate(-35 120 258)"/><rect x="368" y="74" width="10" height="44" rx="3" fill="#3A3835" transform="rotate(-45 373 96)"/></svg>"""
cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(MEDIA, 'osd', 'arm.png'), output_width=800, output_height=600)
print('controls done')

# ---------- 1.2: tickets, perforation, marquee bulbs ----------
def ticket_mask(W, H, r=18, stub=110, notch=17, holes=True, ss=4):
    m = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, W * ss - 1, H * ss - 1], radius=r * ss, fill=255)
    px = (W - stub) * ss
    d.ellipse([px - notch * ss, -notch * ss, px + notch * ss, notch * ss], fill=0)
    d.ellipse([px - notch * ss, (H - notch) * ss, px + notch * ss, (H + notch) * ss], fill=0)
    if holes:
        y = (notch + 12) * ss
        while y < (H - notch - 12) * ss:
            d.ellipse([px - 3 * ss, y - 3 * ss, px + 3 * ss, y + 3 * ss], fill=0); y += 14 * ss
    return m
def ticket(W, H, stroke=0, **kw):
    ss = 4
    m = ticket_mask(W, H, **kw)
    if stroke:
        pad = stroke * ss * 2
        big = Image.new('L', (m.width + pad * 2, m.height + pad * 2), 0); big.paste(m, (pad, pad))
        inner = big.filter(ImageFilter.MinFilter(stroke * ss * 2 + 1)).crop((pad, pad, pad + m.width, pad + m.height))
        m = Image.composite(Image.new('L', m.size, 0), m, inner)
    img = Image.new('RGBA', m.size, (255, 255, 255, 255)); img.putalpha(m)
    return img.resize((W, H), Image.LANCZOS)
save(ticket(470, 260), 'common/ticket.png')
save(ticket(470, 260, stroke=1), 'common/ticket-stroke.png')
save(ticket(780, 212, stub=180, notch=20), 'common/ticket-wide.png')
# marquee bulb: hot core + soft halo
bl = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); ImageDraw.Draw(bl).ellipse([16, 16, 47, 47], fill=(255, 255, 255, 140))
bl = bl.filter(ImageFilter.GaussianBlur(7)); ImageDraw.Draw(bl).ellipse([24, 24, 39, 39], fill=(255, 255, 255, 255))
save(bl, 'common/bulb.png')
print('1.2 textures done')

# ---------- screensaver + repository assets ----------
KODI = os.path.join(os.path.dirname(__file__), '..')
SS = os.path.join(KODI, 'screensaver.afterglow')
SSM = os.path.join(SS, 'resources', 'skins', 'default', 'media')
os.makedirs(SSM, exist_ok=True)
for src, dst in [('osd/record.png', 'ss_record.png'), ('osd/arm.png', 'ss_arm.png'), ('common/grain.png', 'ss_grain.png'), ('masks/circle.png', 'ss_circle.png'),
                 ('common/white.png', 'ss_white.png'), ('common/grad-left.png', 'ss_grad-left.png'), ('common/grad-up.png', 'ss_grad-up.png'), ('common/grad-down.png', 'ss_grad-down.png'),
                 ('home/logo.png', 'ss_logo.png'), ('home/logo-dot.png', 'ss_logo-dot.png'), ('home/logo-big.png', 'ss_logo-big.png'), ('home/logo-big-dot.png', 'ss_logo-big-dot.png'),
                 ('common/tag.png', 'ss_tag.png'), ('common/ticket-wide.png', 'ss_ticket.png'), ('common/bulb.png', 'ss_bulb.png'), ('icons/star.png', 'ss_star.png'), ('common/ambient.jpg', 'ss_ambient.jpg')]:
    shutil.copy(os.path.join(MEDIA, src), os.path.join(SSM, dst))

def brand_icon(kind, size=512):
    """kind: 'screensaver' (record + clock tick) or 'repository' (stack of tickets)"""
    s = 4; S2 = size * s
    im = Image.new('RGBA', (S2, S2), (10, 10, 10, 255)); d = ImageDraw.Draw(im)
    ember = (255, 106, 61, 255)
    if kind == 'screensaver':
        rec = Image.open(os.path.join(MEDIA, 'osd/record.png')).resize((int(S2 * 1.1), int(S2 * 1.1)), Image.LANCZOS)
        im.alpha_composite(rec, (int(S2 * 0.18), int(S2 * 0.18)))
        f = ImageFont.truetype(os.path.join(FONTS_DIR, 'JetBrainsMono-Medium.ttf'), int(S2 * 0.2))
        d = ImageDraw.Draw(im); d.text((int(S2 * 0.08), int(S2 * 0.08)), '23:41', font=f, fill=(242, 240, 236, 255))
        d.ellipse([int(S2 * 0.70), int(S2 * 0.70), int(S2 * 0.78), int(S2 * 0.78)], fill=ember)
    else:
        for k, (dx, dy, col) in enumerate([(0.14, 0.18, (40, 38, 36, 255)), (0.10, 0.34, (64, 61, 58, 255)), (0.06, 0.50, ember)]):
            t = ticket(int(size * 0.84), int(size * 0.36), stub=int(size * 0.2), notch=int(size * 0.04), holes=True)
            t = t.resize((int(S2 * 0.84), int(S2 * 0.36)), Image.LANCZOS)
            tint = Image.new('RGBA', t.size, col); tint.putalpha(t.split()[3]); im.alpha_composite(tint, (int(S2 * dx), int(S2 * dy)))
        f = ImageFont.truetype(os.path.join(FONTS_DIR, 'InterTight-ExtraBold.ttf'), int(S2 * 0.13))
        d = ImageDraw.Draw(im); d.text((int(S2 * 0.12), int(S2 * 0.57)), 'ADMIT', font=f, fill=(10, 10, 10, 255))
    return im.resize((size, size), Image.LANCZOS)
os.makedirs(os.path.join(SS, 'resources'), exist_ok=True)
brand_icon('screensaver').convert('RGB').save(os.path.join(SS, 'resources', 'icon.png'))
RP = os.path.join(KODI, 'repository.afterglow'); os.makedirs(RP, exist_ok=True)
brand_icon('repository').convert('RGB').save(os.path.join(RP, 'icon.png'))
shutil.copy(os.path.join(ROOT, 'resources', 'fanart.jpg'), os.path.join(SS, 'resources', 'fanart.jpg'))
print('screensaver/repository assets done')
