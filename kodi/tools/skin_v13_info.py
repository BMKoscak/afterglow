# Afterglow 1.3 — info page genre chips + studio stamp, weather chip + Weather screen (exec'd after skin_v13.py)

# the genre list lives in build_packs.py; read the names without importing cairo
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_packs.py')).read()
_blk = _src[_src.index('GENRES = {'):_src.index('# ====', _src.index('GENRES = {'))]
_GN = _re13.findall(r"'([^']+)': g_\w+", _blk)
_x = lambda s: s.replace('&', '&amp;')


def _genre_cond(g):
    c = f'String.Contains(ListItem.Genre,{_x(g)})'
    for other in _GN:  # "Action" must not light up for "Action & Adventure"
        if other != g and g in other:
            c += f' + !String.Contains(ListItem.Genre,{_x(other)})'
    return c


def _chip(g):
    w = 62 + round(len(g) * 12.8)
    return (f'<control type="group"><width>{w}</width><height>44</height><visible>{_genre_cond(g)}</visible>'
            f'<control type="image"><left>0</left><top>0</top><width>{w}</width><height>44</height><texture border="16" colordiffuse="glass">common/rr16.png</texture></control>'
            f'<control type="image"><left>12</left><top>8</top><width>28</width><height>28</height><texture colordiffuse="accent">{GENRE_PACK}{_x(g)}.png</texture></control>'
            f'<control type="label"><left>48</left><top>0</top><width>{w - 56}</width><height>44</height><font>f_tag</font><textcolor>text</textcolor><aligny>center</aligny><label>{_x(g)}</label></control></control>')


GENRE_ROW = ('<control type="grouplist"><left>0</left><top>346</top><width>640</width><height>44</height><orientation>horizontal</orientation><itemgap>10</itemgap>'
             '<usecontrolcoords>true</usecontrolcoords><visible>!Skin.HasSetting(nogenreicons)</visible>'
             + ''.join(_chip(g) for g in _GN if g not in ('Sci-Fi', 'Suspense')) + '</control>')

STUDIO_LINE = ('<control type="grouplist"><left>0</left><top>566</top><width>640</width><height>40</height><orientation>horizontal</orientation><itemgap>14</itemgap><usecontrolcoords>true</usecontrolcoords>'
               '<control type="label"><width>auto</width><height>40</height><font>f_tiny</font><textcolor>dim</textcolor><label>$INFO[ListItem.Director,Director  ]</label></control>'
               '<control type="button"><width>auto</width><height>40</height><font>f_tag</font><label>$INFO[ListItem.Studio]</label><textoffsetx>16</textoffsetx>'
               '<textcolor>muted</textcolor><disabledcolor>muted</disabledcolor><enable>false</enable>'
               '<texturenofocus border="16" colordiffuse="40FFFFFF">common/rr16-stroke.png</texturenofocus><texturefocus border="16" colordiffuse="40FFFFFF">common/rr16-stroke.png</texturefocus>'
               '<visible>!String.IsEmpty(ListItem.Studio) + !Skin.HasSetting(nostudiostamp)</visible></control>'
               '<control type="label"><width>auto</width><height>40</height><font>f_tiny</font><textcolor>dim</textcolor><label>$INFO[ListItem.Studio]</label><visible>Skin.HasSetting(nostudiostamp)</visible></control></control>')

_vi = FILES['DialogVideoInfo.xml']
_old_genre = _re13.search(r'<control type="label"><left>0</left><top>350</top>.*?</control>', _vi).group(0)
_vi = _vi.replace(_old_genre, _old_genre.replace('</control>', '<visible>Skin.HasSetting(nogenreicons)</visible></control>', 1) + GENRE_ROW, 1)
_old_studio = _re13.search(r'<control type="label"><left>0</left><top>570</top>.*?</control>', _vi).group(0)
_vi = _vi.replace(_old_studio, STUDIO_LINE, 1)
FILES['DialogVideoInfo.xml'] = _vi

# ------------------------------------------------------------------ weather chip in the home top bar
WEATHER_ON = 'Weather.IsFetched + !String.IsEmpty(Weather.Plugin) + !Skin.HasSetting(noweather) + !Player.HasMedia'
_chipw = ('<control type="button" id="9104"><left>-142</left><top>0</top><width>134</width><height>64</height><label>$INFO[Weather.Temperature]</label>'
          '<font>f_bodyM</font><textoffsetx>58</textoffsetx><textcolor>text</textcolor><focusedcolor>onfocus</focusedcolor>'
          '<texturefocus border="30" colordiffuse="accent">common/pill.png</texturefocus><texturenofocus/>'
          f'<onleft>9000</onleft><onright>9101</onright><onclick>ActivateWindow(Weather)</onclick><visible>{WEATHER_ON}</visible></control>'
          f'<control type="image"><left>-130</left><top>14</top><width>36</width><height>40</height><texture colordiffuse="text">{WEATHER_PACK}$INFO[Weather.FanartCode].png</texture><visible>{WEATHER_ON} + !Control.HasFocus(9104)</visible></control>'
          f'<control type="image"><left>-130</left><top>14</top><width>36</width><height>40</height><texture colordiffuse="onfocus">{WEATHER_PACK}$INFO[Weather.FanartCode].png</texture><visible>{WEATHER_ON} + Control.HasFocus(9104)</visible></control>')
_h = FILES['Home.xml']
_b = _h.index('<control type="button" id="9101">')
_e = _h.index('</control>', _b)
_btn = _h[_b:_e].replace('<onleft>9000</onleft>', '<onleft condition="Control.IsVisible(9104)">9104</onleft><onleft condition="!Control.IsVisible(9104)">9000</onleft>', 1)
FILES['Home.xml'] = _h[:_b] + _chipw + _btn + _h[_e:]

# ------------------------------------------------------------------ Weather screen
_W = lambda k: f'$INFO[Window(Weather).Property({k})]'


def _day(i):
    bg = 'accentsoft' if i == 0 else 'glass'
    kick = 'accent' if i == 0 else 'muted'
    return (f'<control type="group"><left>{i * 246}</left><top>0</top><width>230</width><height>250</height>'
            f'<visible>!String.IsEmpty(Window(Weather).Property(Day{i}.Title))</visible>'
            f'<control type="image"><width>230</width><height>250</height><texture border="24" colordiffuse="{bg}">common/rr24.png</texture></control>'
            + lbl(_W(f'Day{i}.Title'), l=24, t=18, w=190, h=34, font='f_tag', color=kick)
            + f'<control type="image"><left>24</left><top>62</top><width>88</width><height>88</height><texture colordiffuse="text">{WEATHER_PACK}{_W(f"Day{i}.OutlookIcon")}</texture></control>'
            + lbl(_W(f'Day{i}.HighTemp') + '°', l=24, t=160, w=190, h=46, font='f_title', color='white')
            + lbl(_W(f'Day{i}.LowTemp') + '°  ' + _W(f'Day{i}.Outlook'), l=24, t=204, w=190, h=30, font='f_tiny', color='muted')
            + '</control>')


_days = ''.join(_day(i) for i in range(7))
_details = ('Feels like ' + _W('Current.FeelsLike') + '  ·  Humidity ' + _W('Current.Humidity')
            + '  ·  Wind ' + _W('Current.Wind') + '  ·  UV ' + _W('Current.UVIndex'))
put('MyWeather.xml', window(f'''
<include content="Backdrop"><param name="art" value=""/></include>
<include content="TopBar"><param name="title" value="$LOCALIZE[8]"/><param name="sub" value="$INFO[Weather.Location]$INFO[Window(Weather).Property(Updated),  ·  updated ,]"/></include>
<control type="group"><left>96</left><top>170</top>{RISE(150)}<visible>Weather.IsFetched</visible>
 <control type="image"><left>-10</left><top>0</top><width>300</width><height>300</height><texture colordiffuse="accent">{WEATHER_PACK}$INFO[Weather.FanartCode].png</texture></control>
 {lbl('$INFO[Weather.Temperature]', l=320, t=10, w=900, h=170, font='f_huge', color='white')}
 {lbl('$INFO[Weather.Conditions]', l=324, t=180, w=1100, h=56, font='f_title', color='text')}
 {lbl(_details, l=326, t=238, w=1500, h=36, font='f_mono', color='muted')}
</control>
<control type="group"><left>96</left><top>560</top><visible>Weather.IsFetched</visible>{RISE(300)}
 {lbl('This week', l=0, t=0, w=900, h=40, font='f_tag', color='muted')}
 <control type="group"><left>0</left><top>52</top>{_days}</control>
</control>
<control type="group"><left>96</left><top>200</top><visible>!Weather.IsFetched</visible>{RISE(150)}
 {img(WEATHER_PACK + 'na.png', l=0, t=0, w=160, h=160, color='dim')}
 {lbl('No weather yet.', l=-4, t=190, w=1400, h=100, font='f_h1', color='white')}
 {lbl('Pick a weather provider and your town in Settings → Services → Weather.', l=0, t=300, w=1500, h=40, font='f_body', color='muted')}
</control>
<control type="grouplist" id="9000"><left>96</left><top>960</top><width>1200</width><height>76</height><orientation>horizontal</orientation><itemgap>14</itemgap>
 <control type="button" id="2"><width>auto</width><height>70</height><label>$LOCALIZE[184]</label></control>
 <control type="button" id="3"><width>auto</width><height>70</height><label>Next location</label></control>
 <control type="button" id="9002"><width>auto</width><height>70</height><label>Weather settings</label><onclick>ActivateWindow(ServiceSettings)</onclick></control>
</control>''', extra='<defaultcontrol always="true">2</defaultcontrol><backgroundcolor>FF0A0A0A</backgroundcolor>' + anim_fade()))
