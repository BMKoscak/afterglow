"""Builds screensaver.afterglow's window XML. Run: python3 tools/build_screensaver.py"""
import os
from xml.dom import minidom

OUT = os.path.join(os.path.dirname(__file__), '..', 'screensaver.afterglow', 'resources', 'skins', 'default', '1080i', 'screensaver-afterglow.xml')
P = lambda k: f'$INFO[Window.Property({k})]'
IS = lambda k, v: f'String.IsEqual(Window.Property({k}),{v})'
HAS = lambda k: f'!String.IsEmpty(Window.Property({k}))'
ACC = P('accent')


def img(tex, l=0, t=0, w=1920, h=1080, color=None, vis=None, extra='', aspect=None, fade=None, diffuse=None):
    c = f' colordiffuse="{color}"' if color else ''
    d = f' diffuse="{diffuse}"' if diffuse else ''
    return (f'<control type="image"><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height><texture{c}{d}>{tex}</texture>'
            + (f'<aspectratio>{aspect}</aspectratio>' if aspect else '') + (f'<fadetime>{fade}</fadetime>' if fade else '')
            + (f'<visible>{vis}</visible>' if vis else '') + extra + '</control>')


def lbl(text, l, t, w, h, font, color='FFF2F0EC', align='left', vis=None, extra=''):
    return (f'<control type="label"><left>{l}</left><top>{t}</top><width>{w}</width><height>{h}</height><font>{font}</font>'
            f'<textcolor>{color}</textcolor><align>{align}</align><aligny>center</aligny><label>{text}</label>'
            + (f'<visible>{vis}</visible>' if vis else '') + extra + '</control>')


SWAP = (f'<visible>!{IS("swap", "true")}</visible>'
        '<animation type="Visible"><effect type="fade" start="0" end="100" time="900" delay="200"/><effect type="slide" start="-60,0" end="0,0" time="1000" delay="200" tween="cubic" easing="out"/></animation>'
        '<animation type="Hidden"><effect type="fade" start="100" end="0" time="500"/></animation>'
        '<animation type="WindowOpen"><effect type="fade" start="0" end="100" time="1200" delay="400"/></animation>')
BLACK = img('ss_white.png', color='FF000000')
GRAIN = img('ss_grain.png', color='40FFFFFF')


def bulbs(y, n=41, x0=60, step=45):
    a = ''.join(img('ss_bulb.png', x0 + k * step - 16, y - 16, 32, 32, color='FFFFCF8A') for k in range(0, n, 2))
    b = ''.join(img('ss_bulb.png', x0 + k * step - 16, y - 16, 32, 32, color='FFFFCF8A') for k in range(1, n, 2))
    return (f'<control type="group"><visible>{HAS("lights")}</visible>'
            '<control type="group"><animation effect="fade" start="100" end="25" time="700" pulse="true" condition="true">Conditional</animation>' + a + '</control>'
            '<control type="group"><animation effect="fade" start="25" end="100" time="700" pulse="true" condition="true">Conditional</animation>' + b + '</control></control>')


def clock(right=80, top=70, font='ss', vis=None):
    v = f' + {vis}' if vis else ''
    return (f'<control type="group"><left>{1920 - right - 1200}</left><top>{top}</top><visible>{HAS("clock")}{v}</visible>'
            + lbl('$INFO[System.Time(hh:mm)]', 0, 0, 1200, 300, 'f_ssclock', 'E6F2F0EC', 'right')
            + lbl('$INFO[System.Date(DDDD d MMMM)]', 0, 290, 1192, 50, 'f_ssdate', 'FFA6A29B', 'right') + '</control>')


# ------------------------------------------------------------------ NOW SHOWING
now = f'''<control type="group"><visible>{IS("style", "nowshowing")}</visible>
 {BLACK}
 <control type="image"><left>0</left><top>0</top><width>1920</width><height>1080</height><texture background="true">{P("fanart")}</texture><aspectratio>scale</aspectratio><fadetime>1800</fadetime>
  <animation effect="zoom" start="100" end="112" center="960,420" time="42000" tween="sine" easing="inout" pulse="true" condition="true">Conditional</animation></control>
 {img('ss_grad-left.png', 0, 0, 1500, 1080, color='F00A0A0A')}
 {img('ss_grad-down.png', 0, 440, 1920, 640, color='FF0A0A0A')}
 {img('ss_grad-up.png', 0, 0, 1920, 420, color='D90A0A0A')}
 {bulbs(34)}
 {clock(top=74)}
 <control type="group"><left>96</left><top>560</top>{SWAP}
  {img('ss_white.png', 0, 13, 11, 11, color=ACC).replace('ss_white.png', 'ss_circle.png')}
  {lbl('Now showing  ·  Screen ' + P('screen') + '  ·  ' + P('kind'), 24, 0, 1100, 36, 'f_tag', ACC)}
  <control type="image"><left>0</left><top>50</top><width>760</width><height>200</height><texture>{P("logo")}</texture><aspectratio aligny="bottom" align="left">keep</aspectratio><visible>{HAS("logo")}</visible></control>
  <control type="label"><left>-4</left><top>44</top><width>1300</width><height>210</height><font>f_h1</font><textcolor>FFF2F0EC</textcolor><wrapmultiline>true</wrapmultiline><aligny>center</aligny><label>{P("title")}</label><visible>String.IsEmpty(Window.Property(logo))</visible></control>
  <control type="grouplist"><left>0</left><top>272</top><width>1200</width><height>44</height><orientation>horizontal</orientation><itemgap>20</itemgap><usecontrolcoords>true</usecontrolcoords>
   <control type="group"><width>112</width><height>44</height><visible>{HAS("rating")}</visible>
    <control type="image"><left>0</left><top>5</top><width>112</width><height>34</height><texture border="14,0,14,0" colordiffuse="{ACC}">ss_tag.png</texture></control>
    {img('ss_star.png', 18, 14, 16, 16, color='FF0A0A0A')}{lbl(P('rating'), 40, 5, 64, 34, 'f_tag', 'FF0A0A0A')}</control>
   <control type="label"><width>auto</width><height>44</height><font>f_tag</font><textcolor>FFF2F0EC</textcolor><label>{P("year")}</label></control>
   <control type="label"><width>auto</width><height>44</height><font>f_tag</font><textcolor>FFA6A29B</textcolor><label>{P("runtime")}</label></control>
   <control type="label"><width>auto</width><height>44</height><font>f_tag</font><textcolor>FFA6A29B</textcolor><label>{P("genre")}</label></control>
   <control type="label"><width>auto</width><height>44</height><font>f_tag</font><textcolor>FFA6A29B</textcolor><label>{P("mpaa")}</label></control>
  </control>
  <control type="textbox"><left>0</left><top>334</top><width>980</width><height>120</height><font>f_body</font><textcolor>FFCFCBC4</textcolor><label>{P("line")}</label></control>
 </control>
 {img('ss_logo.png', 1920 - 80 - 166, 1080 - 70, 166, 42)}{img('ss_logo-dot.png', 1920 - 80 - 166, 1080 - 70, 166, 42, color=ACC)}
 {GRAIN}
</control>'''

# ------------------------------------------------------------------ NIGHT CLOCK
night = f'''<control type="group"><visible>{IS("style", "clock")}</visible>
 {BLACK}
 <control type="group" id="300"><left>360</left><top>320</top><width>1200</width><height>440</height>
  <visible>!{IS("swap", "true")}</visible>
  <animation type="Visible"><effect type="fade" start="0" end="100" time="2500"/></animation><animation type="Hidden"><effect type="fade" start="100" end="0" time="600"/></animation>
  <animation type="WindowOpen"><effect type="fade" start="0" end="100" time="2000"/></animation>
  {lbl('$INFO[System.Time(hh:mm)]', 0, 0, 1200, 300, 'f_ssclock', P('fg'), 'center')}
  {lbl('$INFO[System.Date(DDDD d MMMM)]', 0, 296, 1200, 56, 'f_ssdate', P('fgdim'), 'center')}
  {img('ss_circle.png', 594, 384, 12, 12, color=ACC, vis='!Player.HasAudio')}
  {lbl('$INFO[MusicPlayer.Artist]  —  $INFO[MusicPlayer.Title]', 0, 366, 1200, 50, 'f_small', P('fgdim'), 'center', vis='Player.HasAudio')}
  {lbl('Add films to your library and this becomes a marquee.', 0, 366, 1200, 50, 'f_tiny', '66A6A29B', 'center', vis=f'{HAS("fallback")} + !Player.HasAudio + Integer.IsLess(System.Uptime(mm),0)')}
 </control>
</control>'''

# ------------------------------------------------------------------ TURNTABLE
R, RX, RY = 900, 120, 90
arm_l, arm_t, arm_w, arm_h = RX + round(240 * R / 1220), RY + round(110 * R / 1220), round(580 * R / 1220), round(435 * R / 1220)
cover = round(R * 0.4); co = (R - cover) // 2
playing = 'Player.HasAudio'
turn = f'''<control type="group"><visible>{IS("style", "turntable")}</visible>
 {BLACK}
 {img('ss_ambient.jpg', 0, 0, 1920, 1080, color='FF0A0A0A')}
 <control type="image"><left>900</left><top>0</top><width>1020</width><height>1080</height><texture background="true" colordiffuse="33FFFFFF">$VAR[_dummy]</texture><visible>false</visible></control>
 <control type="group"><left>{RX}</left><top>{RY}</top><width>{R}</width><height>{R}</height>
  <animation type="WindowOpen"><effect type="fade" start="0" end="100" time="900"/><effect type="slide" start="-300,0" end="0,0" time="1400" tween="cubic" easing="out"/></animation>
  <control type="group"><animation effect="rotate" end="-360" center="{R // 2},{R // 2}" time="2600" loop="true" condition="true">Conditional</animation>
   {img('ss_record.png', 0, 0, R, R)}
   {img('ss_circle.png', co, co, cover, cover, color=ACC)}
   {lbl('afterglow', co, co + cover // 2 - 46, cover, 56, 'f_title', 'FF0A0A0A', 'center')}
   {lbl('Side A  ·  33⅓', co, co + cover // 2 + 10, cover, 30, 'f_tag', 'FF0A0A0A', 'center')}
   <control type="image"><left>{co}</left><top>{co}</top><width>{cover}</width><height>{cover}</height><texture diffuse="ss_circle.png" background="true">$INFO[Player.Art(thumb)]</texture><aspectratio>scale</aspectratio><fadetime>600</fadetime><visible>{playing}</visible></control>
   <control type="image"><left>{co}</left><top>{co}</top><width>{cover}</width><height>{cover}</height><texture diffuse="ss_circle.png" background="true">{P("al_cover")}</texture><aspectratio>scale</aspectratio><fadetime>900</fadetime><visible>!{playing}</visible></control>
   {img('ss_circle.png', R // 2 - 9, R // 2 - 9, 18, 18, color='FF0A0A0A')}
  </control>
 </control>
 {img('ss_arm.png', arm_l, arm_t, arm_w, arm_h, extra=f'<animation effect="rotate" start="-30" end="-30" center="{arm_l + round(arm_w * 0.9)},{arm_t + round(arm_h * 0.1333)}" time="0" condition="true">Conditional</animation>')}
 <control type="group"><left>1140</left><top>380</top>
  <control type="group">{SWAP.replace('<visible>', f'<visible>!{playing} + ')}
   {lbl('From your shelf', 0, 0, 700, 36, 'f_tag', ACC)}
   <control type="label"><left>-4</left><top>40</top><width>720</width><height>200</height><font>f_h1s</font><textcolor>FFF2F0EC</textcolor><wrapmultiline>true</wrapmultiline><aligny>center</aligny><label>{P("al_title")}</label></control>
   {lbl(P('al_artist'), 0, 244, 700, 50, 'f_title', 'FFA6A29B')}
   {lbl(P('al_year') + '$INFO[Window.Property(al_genre),  ·  ,]', 0, 296, 700, 40, 'f_mono', 'FF7F7B74')}
  </control>
  <control type="group"><visible>{playing}</visible>
   {lbl('Now playing', 0, 0, 700, 36, 'f_tag', ACC)}
   <control type="label"><left>-4</left><top>40</top><width>720</width><height>200</height><font>f_h1s</font><textcolor>FFF2F0EC</textcolor><wrapmultiline>true</wrapmultiline><aligny>center</aligny><label>$INFO[MusicPlayer.Title]</label></control>
   {lbl('$INFO[MusicPlayer.Artist]', 0, 244, 700, 50, 'f_title', 'FFA6A29B')}
   {lbl('$INFO[MusicPlayer.Album]$INFO[MusicPlayer.Year,  ·  ,]', 0, 296, 700, 40, 'f_mono', 'FF7F7B74')}
   <control type="progress"><left>0</left><top>360</top><width>640</width><height>4</height><info>Player.Progress</info><texturebg colordiffuse="33FFFFFF">ss_white.png</texturebg><midtexture colordiffuse="{ACC}">ss_white.png</midtexture></control>
  </control>
  <control type="group"><visible>!{playing} + {HAS("shelfempty")}</visible>
   {lbl('Turntable', 0, 0, 700, 36, 'f_tag', ACC)}
   {lbl('Put a record on.', -4, 40, 720, 120, 'f_h1s')}
   {lbl('Albums with cover art from your music library will spin here.', 0, 160, 700, 40, 'f_small', 'FFA6A29B')}
  </control>
 </control>
 <control type="group"><left>{1920 - 80 - 600}</left><top>70</top><visible>{HAS("clock")}</visible>
  {lbl('$INFO[System.Time(hh:mm)]', 0, 0, 600, 90, 'f_time', 'E6F2F0EC', 'right')}
  {lbl('$INFO[System.Date(DDD d MMM)]', 0, 86, 596, 34, 'f_tag', 'FFA6A29B', 'right')}
 </control>
 {GRAIN}
</control>'''

xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<window>
<defaultcontrol>1</defaultcontrol>
<animation type="WindowOpen"><effect type="fade" start="0" end="100" time="700"/></animation>
<animation type="WindowClose"><effect type="fade" start="100" end="0" time="300"/></animation>
<controls>
{now}
{night}
{turn}
<control type="button" id="1"><left>-10</left><top>-10</top><width>1</width><height>1</height><texturefocus/><texturenofocus/><label/></control>
</controls>
</window>
'''
xml = xml.replace('<control type="image"><left>900</left><top>0</top><width>1020</width><height>1080</height><texture background="true" colordiffuse="33FFFFFF">$VAR[_dummy]</texture><visible>false</visible></control>\n', '')
xml = xml.replace(" + Integer.IsLess(System.Uptime(mm),0)", '')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w').write(xml)
minidom.parseString(xml.encode())
print('screensaver xml ok', len(xml))
