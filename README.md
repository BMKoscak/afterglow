<div align="center">

<a href="https://bmkoscak.github.io/afterglow/"><img src="docs/banner.svg" alt="afterglow. — a quiet, cinematic media center for the movies, shows and music on your own disk" width="100%"></a>

<br>

<a href="https://github.com/BMKoscak/afterglow/releases/latest"><img src="https://img.shields.io/github/v/release/BMKoscak/afterglow?style=for-the-badge&labelColor=0A0A0A&color=FF6A3D&label=release" alt="Latest release"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="GPL-3.0 license"></a>
<img src="https://img.shields.io/badge/windows%20·%20macos-desktop-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Windows and macOS">
<img src="https://img.shields.io/badge/kodi%2020%20·%2021-libreelec-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Kodi skin for Kodi 20 Nexus, Kodi 21 Omega and LibreELEC">

<br><br>

**[Live showcase](https://bmkoscak.github.io/afterglow/)** &nbsp;·&nbsp; **[Download](https://github.com/BMKoscak/afterglow/releases/latest)** &nbsp;·&nbsp; [Install the Kodi skin](#kodi--libreelec) &nbsp;·&nbsp; [What's new](#new-in-12) &nbsp;·&nbsp; [FAQ](#faq)

<br>

<img src="docs/demo.gif" alt="Afterglow in motion: home spotlight, poster rows, a show page and the Now Playing record" width="100%">

<sub>Recorded from the real app. The poster art is placeholder art made for the test library.</sub>

</div>

<br>

**Afterglow** is a free, open-source **Kodi skin** for Kodi 20 Nexus, Kodi 21 Omega and **LibreELEC**, and a matching **desktop media player** for Windows and macOS. It turns an external disk full of `Movies`, `TV Shows` and `Music` folders into something that feels like a streaming service, without the streaming service: no server, no account, no subscription. Think of it as a self-hosted, offline-first alternative to Plex or Jellyfin for one screen, with the Kodi skin as its living-room twin.

The look is called *Late Show*: near-black, huge tight type, mono timecodes, a single accent colour, notched ticket-stub tags and a little film grain.

<br>

<a id="what-it-does"></a>
<img src="docs/h-features.svg" alt="01 — What it does" width="100%">

<table>
<tr>
<td width="50%" valign="top">

**Reads your disk**<br>
<sub>Point it at your folders and it works out titles, years, seasons and episodes from messy names (`S01E02`, `1x02`, `Season 1/Episode 2`, `101 Pilot`). Every movie can live in its own subfolder; collections are folders of folders.</sub>

</td>
<td width="50%" valign="top">

**Fetches the good stuff**<br>
<sub>With a free TMDB key it pulls posters, backdrops, title logos, cast, ratings and YouTube trailers. Artwork is cached locally, so everything keeps working when you're offline or the disk is unplugged.</sub>

</td>
</tr>
<tr>
<td valign="top">

**Plays anything on the disk**<br>
<sub>MP4 plays directly. MKV is remuxed on the fly; AVI/Xvid, 10-bit H.264 and HEVC are transcoded with the bundled ffmpeg. Embedded and external subtitles, audio-track switching, resume, and an up-next card that autoplays the next episode.</sub>

</td>
<td valign="top">

**A record player for your music**<br>
<sub>Albums, artists, playlists, liked songs, queue, shuffle and repeat, plus a Now Playing screen with a giant spinning record, a tonearm that lifts when you pause and a live spectrum round the rim.</sub>

</td>
</tr>
<tr>
<td valign="top">

**Made for a couch**<br>
<sub>Everything works with a keyboard, a gamepad or a TV remote. Profiles keep separate watch history, and a stats page shows what you've been watching and listening to.</sub>

</td>
<td valign="top">

**One accent, five moods**<br>
<sub><img src="https://img.shields.io/badge/-Ember-FF6A3D?style=flat-square" alt="Ember"> <img src="https://img.shields.io/badge/-Signal-5B8CFF?style=flat-square" alt="Signal"> <img src="https://img.shields.io/badge/-Sodium-FFB23D?style=flat-square" alt="Sodium"> <img src="https://img.shields.io/badge/-Mint-3DDC97?style=flat-square" alt="Mint"> <img src="https://img.shields.io/badge/-Rose-FF5A78?style=flat-square" alt="Rose"><br>Pick one in Settings (desktop) or Skin settings → Look &amp; feel (Kodi). Try them live on the <a href="https://bmkoscak.github.io/afterglow/#features">showcase page</a>.</sub>

</td>
</tr>
</table>

<br>

<a id="new-in-12"></a>
<img src="docs/h-new.svg" alt="02 — What's new in the Afterglow Kodi skin" width="100%">

### 1.5 · The visualiser

Music gets its own light show. Afterglow ships three original visualisations that run in Kodi's Shadertoy visualiser, so they work on LibreELEC boxes like the Raspberry Pi 5 as well as on desktop Kodi.

<table>
<tr>
<td width="33%" valign="top"><img src="docs/screens/kodi-visualiser-vinyl.jpg" alt="Afterglow Kodi visualiser Vinyl: a spinning record with the spectrum blooming around its rim"><br><b>Vinyl</b><br><sub>A record turns under a warm lamp while the spectrum blooms around its rim.</sub></td>
<td width="33%" valign="top"><img src="docs/screens/kodi-visualiser-marquee.jpg" alt="Afterglow Kodi visualiser Marquee: a wall of cinema bulbs lit by the music"><br><b>Marquee</b><br><sub>A wall of cinema bulbs: bass in the middle, highs at the edges, a chase light around the frame.</sub></td>
<td width="33%" valign="top"><img src="docs/screens/kodi-visualiser-projector.jpg" alt="Afterglow Kodi visualiser Projector: a projector beam and a glowing waveform on a cinema screen"><br><b>Projector</b><br><sub>A beam cuts through a dark room and the waveform glows on the screen.</sub></td>
</tr>
</table>

Turn it on in **Skin settings → Playback → Afterglow visualiser**. Afterglow enables Shadertoy (or installs it from the Kodi repository), loads the three styles and picks it as your visualiser. While music plays, open the controls with OK: **Visualiser full screen** hides the record for a slim caption, and **Visualiser style** switches between the three. Up and down still skip tracks.

### 1.4 · Made for the remote

Afterglow now plays nicely with whatever is in your hand: a TV remote over HDMI-CEC, a small Bluetooth or IR remote, a keyboard, a gamepad, or Kore and Yatse on your phone.

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screens/kodi-now-card.jpg" alt="Afterglow Kodi library Options menu with a Now playing card that returns to full screen"><br>
<b>Now playing, one press away</b><br><sub>While something plays, the Options menu in Movies, TV shows and Music opens on a Now playing card with the poster, time and progress. Press OK and you are back in full screen. Home gets a <b>● Playing</b> shortcut in the menu that does the same.</sub></td>
<td width="50%" valign="top"><img src="docs/screens/kodi-remote.jpg" alt="Afterglow Kodi skin Remote settings page with the remote shortcuts"><br>
<b>Remote shortcuts</b><br><sub>A small keymap, installed with one switch in <b>Skin settings → Remote</b>: hold OK for options, colour buttons jump to Movies, TV shows and Music (blue goes back to what is playing), and while watching, up opens the player controls and down shows info. Keyboards get the same on F1 to F4.</sub></td>
</tr>
</table>

Under the hood, every screen now has its focus ready the moment it opens, so the first press is never lost, and up and down move row by row through Home, the Add-ons hub and every settings page.

### 1.3 · Sound, intro and icon packs

Everything that can be custom in Kodi now is. Install the skin from the repository and these come along on their own:

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screens/kodi-intro.jpg" alt="Afterglow animated intro when Kodi starts: marquee lights, spinning record and wordmark"><br>
<b>An intro, a splash and a startup sound</b><br><sub>When Kodi starts, the marquee lights come on, a record spins up and the wordmark lands with its accent dot, in time with a projector-and-needle-drop startup sound. Any key skips it. A matching splash shows while Kodi loads.</sub></td>
<td width="50%" valign="top"><a href="docs/afterglow-sounds-preview.mp3"><img src="docs/screens/kodi-sound-settings.jpg" alt="Afterglow Kodi skin Sound and intro settings"></a><br>
<b>Late Show interface sounds</b> · <a href="docs/afterglow-sounds-preview.mp3">▶ listen to the reel</a><br><sub>Projector ticks when you move, a needle drop when you select, a velvet swish on back, an intermission chime for notifications and a projector spin-up when a film starts. All 13 sounds are synthesized from scratch by <code>kodi/tools/build_sounds.py</code>.</sub></td>
</tr>
<tr>
<td valign="top"><img src="docs/screens/kodi-info-genres.jpg" alt="Afterglow Kodi info page with genre icon chips and a studio stamp"><br>
<b>Genre chips and studio stamps</b><br><sub>Info pages show each genre as a chip with its own icon, and the studio as a printed stamp. The stamp is drawn from the name, so it works for every studio without copying anyone's logo.</sub></td>
<td valign="top"><img src="docs/screens/kodi-icon-packs.jpg" alt="Afterglow genre icon pack and weather icon pack"><br>
<b>Two icon packs and a Weather screen</b><br><sub>32 genre icons and all 49 Kodi weather codes, drawn as thin lines so they take the accent colour. With a weather provider set, the current conditions sit in the top bar and open a new Weather screen with the week ahead.</sub></td>
</tr>
</table>

All of it can be switched off in **Skin settings → Sound &amp; intro**.

### 1.2 · The Kodi skin grows up

Version 1.2 is all about the Kodi side. Install it from the **Afterglow Kodi repository** and you get the skin, its own screensaver and automatic updates.

<table>
<tr>
<td width="50%" valign="top"><img src="docs/screens/kodi-setup.jpg" alt="Afterglow Kodi skin setup screen for an empty library: marquee lights, ticket cards and a spinning record"><br>
<b>A setup screen, not a blank page</b><br><sub>Before your library has anything in it, Home turns into a dark marquee with chasing lights, a spinning record and three tickets: <i>Movies</i>, <i>TV Shows</i>, <i>Music</i>. Pick one and you go straight to adding that folder.</sub></td>
<td width="50%" valign="top"><img src="docs/screens/kodi-ss-nowshowing.jpg" alt="Afterglow Late Show Kodi screensaver, Now Showing style with library artwork and a huge clock"><br>
<b>The Late Show screensaver</b><br><sub>Installed with the skin and switched on for you. <b>Now Showing</b> drifts your library's artwork like a cinema marquee, <b>Night Clock</b> wanders a giant clock around a black screen so nothing burns in, and <b>Turntable</b> spins what's playing. Or let it surprise you.</sub></td>
</tr>
<tr>
<td valign="top"><img src="docs/screens/kodi-hub.jpg" alt="Afterglow Kodi add-ons hub showing installed video, music and program add-ons"><br>
<b>Add-ons that are actually your add-ons</b><br><sub>Home → Add-ons now shows what you have installed, in rows by type, with the focused add-on's art and summary. Getting more, searching, updates and install-from-zip are one press away.</sub></td>
<td valign="top"><img src="docs/screens/kodi-settings.jpg" alt="Afterglow Kodi skin settings with accent colour swatches, artwork, grain and motion options"><br>
<b>Make it yours</b><br><sub>Skin settings now cover the accent colour (one press, no digging), every menu item and home row, what the spotlight features, full-bleed or framed artwork, film grain, motion, and a time-of-day greeting with your name.</sub></td>
</tr>
<tr>
<td valign="top"><img src="docs/screens/kodi-ticket.jpg" alt="Now Showing ticket overlay sliding in when a film starts in Kodi"><br>
<b>Now Showing</b><br><sub>When a film starts, an admit-one ticket with the title, year, genre and resolution slides in for a few seconds, then gets out of the way.</sub></td>
<td valign="top"><img src="docs/screens/kodi-fullbleed.jpg" alt="Afterglow Kodi home with full-bleed artwork option"><br>
<b>Full-bleed or framed</b><br><sub>Keep the artwork in its framed panel, or let it fill the whole screen behind the text. Also new: a greeting above the spotlight, and the focus circle on the top-bar icons is finally centred.</sub></td>
</tr>
</table>

<details>
<summary><b>More from 1.2</b></summary>
<br>

| | |
|:--|:--|
| <img src="docs/screens/kodi-ss-turntable.jpg" alt="Late Show screensaver, Turntable style"><br><sub>**Turntable** · albums from your shelf, or what's playing</sub> | <img src="docs/screens/kodi-ss-nightclock.jpg" alt="Late Show screensaver, Night Clock style"><br><sub>**Night Clock** · almost black, slowly wandering</sub> |
| <img src="docs/screens/kodi-pause.jpg" alt="You're watching pause screen"><br><sub>**Pause** · "You're watching" fades in after a few seconds</sub> | <img src="docs/screens/kodi-home.jpg" alt="Afterglow Kodi home with greeting"><br><sub>**Greeting** · good morning, afternoon or evening</sub> |

The pause screen, Up Next card and the new ticket now live in an overlay dialog, so they show on every Kodi build (some builds never drew them before).

</details>

<br>

<a id="screens"></a>
<img src="docs/h-screens.svg" alt="03 — Screens" width="100%">

<details open>
<summary><b>Desktop app</b> &nbsp;<sub>Windows · macOS</sub></summary>
<br>

| | |
|:--|:--|
| <img src="docs/screens/desktop-home.jpg" alt="Home spotlight"><br><sub>**Home** · a rotating spotlight with the art framed on the right</sub> | <img src="docs/screens/desktop-show.jpg" alt="Show page"><br><sub>**Show page** · seasons, episodes, cast and file info</sub> |
| <img src="docs/screens/desktop-rows.jpg" alt="Rows"><br><sub>**Rows** · continue watching, recently added, up next</sub> | <img src="docs/screens/desktop-movies.jpg" alt="Movies"><br><sub>**Library** · filters by genre, watched state and sort</sub> |
| <img src="docs/screens/desktop-nowplaying.jpg" alt="Now playing"><br><sub>**Now playing** · the record, the tonearm, the spectrum</sub> | <img src="docs/screens/desktop-album.jpg" alt="Album"><br><sub>**Album** · play, shuffle, queue or add to a playlist</sub> |
| <img src="docs/screens/desktop-stats.jpg" alt="Stats"><br><sub>**Stats** · hours watched, streaks, top shows and genres</sub> | <img src="docs/screens/desktop-settings.jpg" alt="Settings"><br><sub>**Settings** · subtitles, playback, profiles and accent</sub> |

</details>

<details>
<summary><b>Kodi skin</b> &nbsp;<sub>Kodi 20 · Kodi 21 · LibreELEC</sub></summary>
<br>

| | |
|:--|:--|
| <img src="docs/screens/kodi-home.jpg" alt="Kodi home"><br><sub>**Spotlight** · the same hero as the desktop app</sub> | <img src="docs/screens/kodi-rows.jpg" alt="Kodi rows"><br><sub>**Rows** · continue watching and your shows, by remote</sub> |
| <img src="docs/screens/kodi-movies.jpg" alt="Kodi movies"><br><sub>**Poster wall** · crisp focus rings, watched ticks, ticket tags</sub> | <img src="docs/screens/kodi-info.jpg" alt="Kodi info"><br><sub>**Info page** · play, trailer, cast</sub> |

</details>

<br>

<a id="install"></a>
<img src="docs/h-install.svg" alt="04 — Install" width="100%">

### Desktop (Windows, macOS)

1. Grab the installer from **[Releases](https://github.com/BMKoscak/afterglow/releases/latest)**:

   | System | File |
   |:--|:--|
   | Windows | `Afterglow-x.y.z-win-x64.exe` (installer) or `Afterglow-x.y.z-portable.exe` (no install) |
   | macOS (Apple silicon) | `Afterglow-x.y.z-mac-arm64.dmg` |

2. Open it and pick your disk. Folders named **Movies**, **TV Shows** and **Music** are found on their own; you can add or remove folders by hand.
3. *(Optional, recommended)* Get a free API key at [themoviedb.org](https://www.themoviedb.org/settings/api) and paste it into **Settings → Metadata** for posters, logos and trailers.

<details>
<summary><b>macOS says the app "can't be opened"</b></summary>
<br>

The builds aren't signed with an Apple developer certificate. Right-click **Afterglow** in Applications, choose **Open**, then **Open** again. You only need to do this once.

</details>

<details>
<summary><b>Run it from source instead</b></summary>
<br>

Needs [Node.js](https://nodejs.org) 18 or newer.

```bash
git clone https://github.com/BMKoscak/afterglow.git
cd afterglow/desktop
npm install
npm start
```

</details>

### Kodi / LibreELEC

Afterglow installs from its own **Kodi repository**, which brings the Late Show screensaver, interface sounds and icon packs along and keeps everything up to date. It works on Kodi 20 Nexus and Kodi 21 Omega, on LibreELEC, CoreELEC, OSMC, Android TV boxes, Windows, macOS and Linux.

1. **Settings → System → Add-ons** → turn on **Unknown sources**.
2. Get the repository zip, one of two ways:
   - **No USB stick:** **Settings → File manager → Add source**, type `https://thebenn.me/afterglow/kodi-repo/` and name it `afterglow`.
   - **Download:** [`repository.afterglow-1.0.0.zip`](https://github.com/BMKoscak/afterglow/raw/main/docs/kodi-repo/repository.afterglow-1.0.0.zip) (also attached to every [release](https://github.com/BMKoscak/afterglow/releases/latest)) and copy it to the box, for example to the LibreELEC Samba share `\\LIBREELEC\Downloads`.
3. **Add-ons → Install from zip file** → `afterglow` (or wherever you put it) → `repository.afterglow-1.0.0.zip`.
4. **Add-ons → Install from repository → Afterglow Repository → Look and feel → Skin → Afterglow → Install.** Kodi installs the screensaver, sounds and icon packs with it and asks whether to switch skin: say **Yes**.
5. Home now shows the setup screen. Pick **Movies**, **TV Shows** or **Music**, add your folder, set its content type, and Kodi scans it in.

> [!TIP]
> For **Movies**, turn on *"Movies are in separate folders that match the movie title"* so Kodi picks up the posters and logos sitting in each folder. And turn off **Settings → Media → Videos → Show parent folder items**, or a `..` tile sits at the start of every poster wall.

<br>

<a id="your-disk"></a>
<img src="docs/h-library.svg" alt="05 — Your disk" width="100%">

Afterglow is forgiving, but this layout works best in both the app and Kodi:

```text
Movies/
├── Blade Runner 2049 (2017)/
│   ├── Blade.Runner.2049.2017.2160p.mkv
│   ├── poster.jpg  fanart.jpg  clearlogo.png      ← optional, used before TMDB
│   └── Blade.Runner.2049.2017.2160p.en.srt
└── Collection/
    ├── Alien (1979)/
    └── Aliens (1986)/
TV Shows/
└── From/
    ├── Season 1/
    │   ├── From.S01E01.Long.Day.mkv
    │   └── From.S01E02.The.Way.Things.Are.Now.mkv
    └── Season 2/
Music/
└── Artist/
    └── Album/
        ├── 01 - Track.flac
        └── cover.jpg
```

<details>
<summary><b>Episode names that are understood</b></summary>
<br>

| Pattern | Example |
|:--|:--|
| `SxxEyy` | `From.S02E05.mkv` |
| `1x05` | `Ghosts 1x05.mp4` |
| Folder + `Episode N` | `Season 2/Episode 05.avi` |
| `101` style, matched to its season folder | `S01/101 Pilot.mkv` |
| Loose files numbered in order | `Death in Paradise/01.mkv` |

Kodi itself is stricter: it wants `S01E01`-style names to import episodes.

</details>

<br>

<a id="controls"></a>
<img src="docs/h-keys.svg" alt="06 — Controls" width="100%">

| Anywhere | | Player | | Music |
|:--|:--|:--|:--|:--|
| <kbd>←</kbd> <kbd>→</kbd> <kbd>↑</kbd> <kbd>↓</kbd> move focus | | <kbd>Space</kbd> / <kbd>K</kbd> play · pause | | <kbd>Space</kbd> play · pause |
| <kbd>Enter</kbd> open | | <kbd>←</kbd> <kbd>→</kbd> or <kbd>J</kbd> <kbd>L</kbd> ±10 s | | <kbd>J</kbd> <kbd>L</kbd> ±10 s |
| <kbd>Esc</kbd> / <kbd>Backspace</kbd> back | | <kbd>↑</kbd> <kbd>↓</kbd> volume | | media keys work too |
| <kbd>/</kbd> or <kbd>Ctrl</kbd>+<kbd>K</kbd> search | | <kbd>F</kbd> fullscreen · <kbd>M</kbd> mute | | |
| gamepad: D-pad, A, B | | <kbd>N</kbd> next episode · <kbd>S</kbd> subtitles | | |

<br>

<a id="build-it-yourself"></a>
<img src="docs/h-build.svg" alt="07 — Build it yourself" width="100%">

```bash
cd desktop
npm install
npm run dist:win     # on Windows → installer + portable .exe in desktop/dist
npm run dist:mac     # on macOS   → .dmg in desktop/dist
```

Publishing a release tagged like `v1.2.0` runs the [release workflow](.github/workflows/release.yml), which builds the Windows and macOS installers and attaches them, together with the Kodi repository, skin and screensaver zips.

The Kodi skin is **generated**: the XML, textures and fonts come from Python scripts, so layout tweaks happen in code instead of in 50 hand-edited XML files. One command rebuilds the skin for both Kodi versions, the screensaver and the repository:

```bash
pip install pillow cairosvg
pip install numpy cairocffi
python3 kodi/tools/make_textures.py     # icons, frames, tickets, record, tonearm, logo, add-on icons
python3 kodi/tools/build_repo.py        # sounds, icon packs, splash, skin (Kodi 20 + 21), screensaver, repository → docs/kodi-repo/
```

`docs/kodi-repo/` is what Kodi reads (`omega/` for Kodi 21, `nexus/` for Kodi 20), served straight from this repository.

<br>

<a id="under-the-hood"></a>
<img src="docs/h-inside.svg" alt="08 — Under the hood" width="100%">

```mermaid
flowchart LR
    disk[("External disk<br/>Movies · TV Shows · Music")] --> scan["Scanner<br/>names → titles, seasons, episodes<br/>music tags → albums"]
    scan --> lib[("library.json")]
    tmdb["TMDB<br/>posters · logos · trailers"] --> meta[("meta + image cache")]
    lib --> ui["Renderer<br/>views · player · music · nav"]
    meta --> ui
    ui -- "/stream?t=…" --> srv["Local server · 127.0.0.1<br/>direct · remux · transcode"]
    srv -- ffmpeg --> disk
```

<details>
<summary><b>Repository layout</b></summary>
<br>

```text
desktop/              Electron app
  src/main/           scanner, TMDB client, local media server, storage
  src/renderer/       UI: views, player, music, keyboard/gamepad navigation, styles
kodi/
  skin.afterglow/          the Kodi skin (generated)
  screensaver.afterglow/   Late Show screensaver + skin helper script
  resource.uisounds.afterglow/                 Late Show interface sounds (generated)
  resource.images.moviegenreicons.afterglow/   genre icon pack (generated)
  resource.images.weathericons.afterglow/      weather icon pack (generated)
  repository.afterglow/    the Kodi repository add-on
  tools/                   make_textures.py, build_skin.py, build_screensaver.py, build_sounds.py, build_packs.py, build_repo.py
docs/                      README art, the GitHub Pages showcase and the Kodi repository (docs/kodi-repo)
```

</details>

<details>
<summary><b>How playback picks a mode</b></summary>
<br>

Each file is probed with ffprobe once:

- **Direct**: H.264 (8-bit), VP9 or AV1 video with one AAC/MP3/Opus/FLAC track in MP4, WebM or MOV is served as-is with range requests, so seeking is instant.
- **Remux**: the same codecs in MKV (or with several audio tracks) are repackaged to fragmented MP4 (`-c:v copy`), with audio converted to AAC stereo when needed. Seeks restart the stream from the nearest keyframe so the clock stays honest.
- **Transcode**: anything the browser engine can't decode (Xvid, 10-bit or 4:4:4 H.264, HEVC without hardware support) is re-encoded with `libx264 veryfast`, capped at 1080p.

Embedded subtitles are extracted to WebVTT once and cached; external `.srt` files are converted (with a cp1250 fallback for Central European subtitles).

</details>

<details>
<summary><b>Where your data lives</b></summary>
<br>

Settings, profiles, watch history and the artwork cache live in `%APPDATA%/Afterglow` (Windows) or `~/Library/Application Support/Afterglow` (macOS). Nothing leaves your computer except TMDB lookups (titles and years) and trailer embeds from YouTube.

</details>

<br>

<a id="faq"></a>
<img src="docs/h-faq.svg" alt="09 — FAQ" width="100%">

<details>
<summary><b>Which Kodi versions does the Afterglow skin support?</b></summary>
<br>

Kodi 21 "Omega" and Kodi 20 "Nexus". The repository serves the right build to each (Kodi checks its own version), so the same install steps work on both. That covers current LibreELEC, CoreELEC and OSMC releases.

</details>

<details>
<summary><b>How do I install a Kodi skin on LibreELEC without a USB stick?</b></summary>
<br>

Add `https://thebenn.me/afterglow/kodi-repo/` as a source in **Settings → File manager → Add source**, then use **Add-ons → Install from zip file** and pick that source. After that, install the skin from **Install from repository → Afterglow Repository**.

</details>

<details>
<summary><b>How do I change the screensaver or its style?</b></summary>
<br>

**Settings → Skin settings → Screensaver**. Pick Now Showing, Night Clock, Turntable or Surprise me, set how long each title stays up, the clock and the Night Clock brightness. The screensaver follows the skin's accent colour.

</details>

<details>
<summary><b>The visualiser switch says Shadertoy is not available. What now?</b></summary>
<br>

The Afterglow visualiser runs inside Kodi's Shadertoy visualiser, a small add-on Kodi needs to have for your device. On LibreELEC and on Windows, macOS and most Linux builds it comes from the official repository: install it from **Add-ons → Install from repository → Visualisations → Shadertoy**, then flip the switch again. The shaders are written for OpenGL ES 2, so they run on a Raspberry Pi.

</details>

<details>
<summary><b>Does it work with my TV remote?</b></summary>
<br>

Yes. Afterglow only needs arrows, OK and Back, so any remote Kodi understands works: HDMI-CEC TV remotes, small Bluetooth or IR remotes, keyboards, gamepads and phone apps like Kore and Yatse. For extra shortcuts (hold OK for options, colour buttons, up and down in the player), turn on **Skin settings → Remote → Remote shortcuts**. It installs a small keymap, `afterglow-remote.xml`, in your Kodi keymaps folder and removes it again when you switch it off.

</details>

<details>
<summary><b>How do I turn the sounds or the intro off?</b></summary>
<br>

**Settings → Skin settings → Sound & intro.** Switch between the Late Show sounds, Kodi's default sounds or none, turn the intro off, or remove the splash. Kodi's own **Settings → System → Audio → Play GUI sounds** controls the volume and whether sounds play during playback.

</details>

<details>
<summary><b>Home is empty, or the setup screen won't go away</b></summary>
<br>

The setup screen shows until Kodi's library has something in it. Adding a folder isn't enough: set its content type (Movies, TV shows or Music) and let Kodi scan it. If Kodi doesn't recognise the files, check the [naming guide](#your-disk).

</details>

<details>
<summary><b>Is this a Plex or Jellyfin replacement?</b></summary>
<br>

For one screen with a disk plugged in, yes: there's no server to run, no account and nothing leaves your machine except TMDB lookups. It doesn't stream to other devices over the internet; if you need that, Plex and Jellyfin are the right tools, and the Afterglow Kodi skin still works with Kodi's Jellyfin and Plex add-ons.

</details>

<details>
<summary><b>Can I go back to Estuary?</b></summary>
<br>

**Settings → Interface → Skin** and pick Estuary. Your library and add-ons don't change; the Afterglow screensaver stays installed until you switch screensaver or uninstall it.

</details>

<br>

<a id="license"></a>
<img src="docs/h-license.svg" alt="10 — License" width="100%">

Released under the **[GNU General Public License v3.0 or later](LICENSE)**: use it, study it, change it and share it. If you distribute a modified version, it has to stay open source under the same licence, with its source code available.

The bundled fonts, [Inter Tight](https://github.com/googlefonts/inter-tight) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), are under the SIL Open Font License; their license files sit next to the fonts. Movie and show data come from [TMDB](https://www.themoviedb.org); this product uses the TMDB API but is not endorsed or certified by TMDB. ffmpeg is bundled through [ffmpeg-static](https://github.com/eugeneware/ffmpeg-static).

<br>

<div align="center">
<sub>Made in Slovenia by <a href="https://github.com/BMKoscak">BMKoscak</a> &nbsp;·&nbsp; <b>afterglow<span>.</span></b></sub>
</div>
