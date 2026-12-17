# Afterglow 1.2 — home additions (exec'd by build_skin.py before the Home window is built)

# time-of-day greeting, optional name from Skin Settings
def _hours(hs):
    return '[' + ' | '.join(f'String.IsEqual(System.Time(h),{h})' for h in hs) + ']'
_PM, _AM, _24 = 'String.IsEqual(System.Time(xx),PM)', 'String.IsEqual(System.Time(xx),AM)', 'String.IsEmpty(System.Time(xx))'
# Kodi's System.Time(start,end) boolean is unreliable, so read the hour (12h or 24h) instead
VARS.append('<variable name="Greeting">'
            f'<value condition="!{_PM} + {_hours(range(5, 12))}">Good morning</value>'
            f'<value condition="[{_PM} + {_hours([12, 1, 2, 3, 4, 5])}] | [{_24} + {_hours(range(12, 18))}]">Good afternoon</value>'
            f'<value condition="[{_PM} + {_hours([6, 7, 8, 9])}] | [{_24} + {_hours(range(18, 22))}]">Good evening</value>'
            '<value>Late show tonight</value></variable>')

# spotlight source (Skin.SelectBool picks exactly one)
SPOT_SOURCES = [  # bool, label, playlist
    ('', 'Random films', 'spotlight.xsp'),
    ('spot_recent', 'Recently added', 'spotlight_recent.xsp'),
    ('spot_toprated', 'Critically acclaimed', 'spotlight_toprated.xsp'),
    ('spot_unwatched', 'Unwatched films', 'spotlight_unwatched.xsp'),
    ('spot_progress', 'Continue watching', 'spotlight_progress.xsp'),
    ('spot_shows', 'TV shows', 'spotlight_shows.xsp'),
]
VARS.append('<variable name="SpotlightPath">' + ''.join(
    f'<value condition="Skin.HasSetting({b})">special://skin/playlists/{f}</value>' for b, _, f in SPOT_SOURCES[1:])
    + f'<value>special://skin/playlists/{SPOT_SOURCES[0][2]}</value></variable>')
VARS.append('<variable name="SpotlightName">' + ''.join(
    f'<value condition="Skin.HasSetting({b})">{l}</value>' for b, l, _ in SPOT_SOURCES[1:])
    + f'<value>{SPOT_SOURCES[0][1]}</value></variable>')

EXPS['EmptyLibrary'] = '!Library.HasContent(movies) + !Library.HasContent(tvshows) + !Library.HasContent(music) + !Library.HasContent(musicvideos)'

HELPER = 'screensaver.afterglow'
# one helper run per new version of the setup (1.2: screensaver, 1.3: sounds + splash)
FIRSTRUN = f'<onload condition="[!Skin.HasSetting(firstrun_ss) | !Skin.HasSetting(firstrun_13) | !Skin.HasSetting(firstrun_14)] + System.HasAddon(screensaver.afterglow)">RunScript({HELPER},firstrun)</onload>'

# ------------------------------------------------------------------ setup screen (empty library)
def _bulbs(y, n=23, x0=96, step=44, delay0=0):
    odd = ''.join(img('common/bulb.png', l=x0 + k * step - 16, t=y - 16, w=32, h=32, color='bulb',
                      anim=f'<animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="200" delay="{delay0 + k * 35}"/></animation>')
                  for k in range(0, n, 2))
    even = ''.join(img('common/bulb.png', l=x0 + k * step - 16, t=y - 16, w=32, h=32, color='bulb',
                       anim=f'<animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="200" delay="{delay0 + k * 35}"/></animation>')
                   for k in range(1, n, 2))
    chase_a = '<animation effect="fade" start="100" end="30" time="650" pulse="true" condition="!Skin.HasSetting(nomotion)">Conditional</animation>'
    chase_b = '<animation effect="fade" start="30" end="100" time="650" pulse="true" condition="!Skin.HasSetting(nomotion)">Conditional</animation>'
    return f'<control type="group">{chase_a}{odd}</control><control type="group">{chase_b}{even}</control>'

TICKETS = [  # id, number, title, sub, icon, onclick
    (7001, '01', 'Movies', 'Add your film folder', 'film', 'ActivateWindow(Videos,sources://video/,return)'),
    (7002, '02', 'TV Shows', 'Add your series folder', 'tv', 'ActivateWindow(Videos,sources://video/,return)'),
    (7003, '03', 'Music', 'Add your music folder', 'music', 'ActivateWindow(Music,sources://music/,return)'),
]
def _ticket(k, cid, num, title, sub, icon, oc):
    x = 96 + k * 500
    f = f'Control.HasFocus({cid})'
    nav = (f'<onleft>{cid - 1 if k else 7003}</onleft><onright>{cid + 1 if k < 2 else 7001}</onright><onup>9000</onup>'
           '<ondown condition="Integer.IsGreater(Container(7100).NumItems,0)">7100</ondown><ondown condition="!Integer.IsGreater(Container(7100).NumItems,0)">7200</ondown>')
    lift = (f'<animation effect="zoom" start="100" end="106" center="235,130" time="320" tween="back" easing="out" condition="{f}">Conditional</animation>'
            f'<animation effect="rotate" start="0" end="2" center="235,130" time="320" tween="back" easing="out" condition="{f}">Conditional</animation>')
    def face(col, mono, focused):
        return (f'<control type="group"><visible>{f if focused else "!" + f}</visible>'
                + lbl(f'Admit one  ·  No. 00{num}', l=34, t=24, w=320, h=30, font='f_tag', color=mono)
                + lbl(title, l=34, t=80, w=320, h=70, font='f_ticket', color=col)
                + lbl(sub, l=34, t=146, w=320, h=36, font='f_small', color=col if focused else 'muted')
                + lbl('Row A  ·  Seat ' + num, l=34, t=204, w=320, h=30, font='f_tiny', color=mono)
                + img(f'icons/{icon}.png', l=391, t=62, w=48, h=48, color=col)
                + lbl('#' + num, l=360, t=146, w=110, h=60, font='f_title', color=col, align='center')
                + '</control>')
    deal = (f'<animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="500" delay="{700 + k * 140}"/>'
            f'<effect type="slide" start="0,160" end="0,0" time="800" delay="{700 + k * 140}" tween="back" easing="out"/>'
            f'<effect type="rotate" start="{-8 + k * 4}" end="0" center="235,130" time="800" delay="{700 + k * 140}" tween="cubic" easing="out"/></animation>')
    return f'''<control type="group"><left>{x}</left><top>566</top><width>470</width><height>260</height>{deal}
 <control type="button" id="{cid}"><left>0</left><top>0</top><width>470</width><height>260</height><label/>
  <texturefocus colordiffuse="accent">common/ticket.png</texturefocus><texturenofocus colordiffuse="E6141413">common/ticket.png</texturenofocus>{nav}<onclick>{oc}</onclick>{lift}</control>
 <control type="image"><left>0</left><top>0</top><width>470</width><height>260</height><texture colordiffuse="40FFFFFF">common/ticket-stroke.png</texture><visible>!{f}</visible></control>
 <control type="group">{lift}{face('onfocus', 'onfocus', True)}{face('text', 'accent', False)}</control>
</control>'''

def _tickets():
    return '\n'.join(_ticket(k, *t) for k, t in enumerate(TICKETS))

SETUP_HOME = f'''<!-- setup screen: shown until the library has something in it -->
<control type="group"><visible>$EXP[EmptyLibrary]</visible>
 <animation effect="fade" time="400">VisibleChange</animation>
 <!-- the record, spinning slowly off the right edge -->
 <control type="group"><left>1180</left><top>130</top><width>1000</width><height>1000</height>
  <animation type="WindowOpen" reversible="false"><effect type="fade" start="0" end="100" time="900" delay="200"/><effect type="slide" start="400,0" end="0,0" time="1400" delay="200" tween="cubic" easing="out"/></animation>
  <control type="group"><animation effect="rotate" end="-360" center="500,500" time="5200" loop="true" condition="!Skin.HasSetting(nomotion)">Conditional</animation>
   {img('osd/record.png', l=0, t=0, w=1000, h=1000)}
   {img('common/circle.png', l=300, t=300, w=400, h=400, color='accent')}
   {lbl('afterglow', l=300, t=420, w=400, h=60, font='f_title', color='onfocus', align='center')}
   {lbl('Side A  ·  33 rpm', l=300, t=478, w=400, h=30, font='f_tag', color='onfocus', align='center')}
   {lbl('Late Show Recordings', l=300, t=540, w=400, h=30, font='f_tiny', color='onfocus', align='center')}
   {img('common/circle.png', l=490, t=490, w=20, h=20, color='bg')}
  </control>
 </control>
 <control type="image"><left>1377</left><top>220</top><width>475</width><height>357</height><texture>osd/arm.png</texture>
  <animation effect="rotate" start="-32" end="-32" center="1804,268" time="0" condition="true">Conditional</animation>
  <animation type="WindowOpen" reversible="false"><effect type="rotate" start="-24" end="0" center="1804,268" time="1400" delay="1400" tween="cubic" easing="inout"/></animation></control>
 {img('common/grad-left.png', l=0, t=0, w=1500, h=1080, color='E60A0A0A')}
 <!-- marquee -->
 {_bulbs(186, delay0=300)}
 <control type="group"><left>96</left><top>0</top>{RISE(250)}
  {img('common/circle.png', l=0, t=232, w=11, h=11, color='accent')}
  {lbl('Tonight  ·  $INFO[System.Date(DDDD d MMMM)]', l=24, t=218, w=900, h=36, font='f_tag', color='muted')}
  {lbl("The marquee is dark.", l=-4, t=258, w=1100, h=104, font='f_h1', color='white')}
  {lbl("Let's light it up.", l=-4, t=350, w=1100, h=104, font='f_h1', color='accent')}
  {lbl('Point Afterglow at your disk and pick what to add first.', l=0, t=462, w=1100, h=40, font='f_body', color='muted')}
 </control>
 {_bulbs(526, delay0=700)}
 {_tickets()}
 {lbl('After adding a folder, set its content type so Kodi can fetch posters, plots and ratings.', l=96, t=846, w=1500, h=30, font='f_tiny', color='dim')}
 <!-- add-ons -->
 <control type="group"><left>96</left><top>900</top>{RISE(1200)}
  {lbl('Or open one of your add-ons', l=0, t=0, w=900, h=34, font='f_tag', color='muted', vis='Integer.IsGreater(Container(7100).NumItems,0)')}
  <control type="list" id="7100"><left>-10</left><top>40</top><width>1814</width><height>90</height><orientation>horizontal</orientation>
   <onup>7001</onup><onback>SetFocus(7001)</onback>
   <visible>Integer.IsGreater(Container(7100).NumItems,0)</visible>
   <itemlayout width="330" height="90"><control type="image"><left>10</left><top>8</top><width>310</width><height>76</height><texture border="16" colordiffuse="glass">common/rr16.png</texture></control>
    {img('$INFO[ListItem.Icon]', l=24, t=18, w=56, h=56, aspect='keep')}{lbl('$INFO[ListItem.Label]', l=96, t=8, w=210, h=76, font='f_smallM', color='text')}</itemlayout>
   <focusedlayout width="330" height="90"><control type="image"><left>10</left><top>8</top><width>310</width><height>76</height><texture border="16" colordiffuse="accent">common/rr16.png</texture><visible>Control.HasFocus(7100)</visible></control>
    <control type="image"><left>10</left><top>8</top><width>310</width><height>76</height><texture border="16" colordiffuse="glass2">common/rr16.png</texture><visible>!Control.HasFocus(7100)</visible></control>
    {img('$INFO[ListItem.Icon]', l=24, t=18, w=56, h=56, aspect='keep')}{lbl('$INFO[ListItem.Label]', l=96, t=8, w=210, h=76, font='f_smallM', color='onfocus', scroll=True, vis='Control.HasFocus(7100)')}{lbl('$INFO[ListItem.Label]', l=96, t=8, w=210, h=76, font='f_smallM', color='text', vis='!Control.HasFocus(7100)')}</focusedlayout>
   <content target="videos">addons://sources/video/</content>
  </control>
  <control type="button" id="7200"><left>0</left><top>40</top><width>420</width><height>76</height><label>Browse add-ons  →</label><onup>7001</onup><onclick>ActivateWindow(1120)</onclick>
   <visible>!Integer.IsGreater(Container(7100).NumItems,0)</visible></control>
 </control>
</control>'''
