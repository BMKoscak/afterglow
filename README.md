<div align="center">

<a href="https://bmkoscak.github.io/afterglow/"><img src="docs/banner.svg" alt="afterglow. — a quiet, cinematic media center for the movies, shows and music on your own disk" width="100%"></a>

<br>

<a href="https://github.com/BMKoscak/afterglow/releases/latest"><img src="https://img.shields.io/github/v/release/BMKoscak/afterglow?style=for-the-badge&labelColor=0A0A0A&color=FF6A3D&label=release" alt="Latest release"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="MIT license"></a>
<img src="https://img.shields.io/badge/windows%20·%20macos-desktop-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Windows and macOS">
<img src="https://img.shields.io/badge/kodi%2021-libreelec%2012-F2F0EC?style=for-the-badge&labelColor=0A0A0A" alt="Kodi 21 and LibreELEC 12">

<br><br>

**[Live showcase](https://bmkoscak.github.io/afterglow/)** &nbsp;·&nbsp; **[Download](https://github.com/BMKoscak/afterglow/releases/latest)** &nbsp;·&nbsp; [Install](#install) &nbsp;·&nbsp; [Controls](#controls) &nbsp;·&nbsp; [Build](#build-it-yourself)

<br>

<img src="docs/demo.gif" alt="Afterglow in motion: home spotlight, poster rows, a show page and the Now Playing record" width="100%">

<sub>Recorded from the real app. The poster art is placeholder art made for the test library.</sub>

</div>

<br>

Afterglow turns an external disk full of `Movies`, `TV Shows` and `Music` folders into something that feels like a streaming service, without the streaming service. There is a **desktop app** for Windows and macOS, and a **matching Kodi skin** for the living-room box, so both screens look and behave the same.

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
<sub><img src="https://img.shields.io/badge/-Ember-FF6A3D?style=flat-square" alt="Ember"> <img src="https://img.shields.io/badge/-Signal-5B8CFF?style=flat-square" alt="Signal"> <img src="https://img.shields.io/badge/-Sodium-FFB23D?style=flat-square" alt="Sodium"> <img src="https://img.shields.io/badge/-Mint-3DDC97?style=flat-square" alt="Mint"> <img src="https://img.shields.io/badge/-Rose-FF5A78?style=flat-square" alt="Rose"><br>Pick one in Settings (desktop) or Skin → Colours (Kodi). Try them live on the <a href="https://bmkoscak.github.io/afterglow/#features">showcase page</a>.</sub>

</td>
</tr>
</table>

<br>

<a id="screens"></a>
<img src="docs/h-screens.svg" alt="02 — Screens" width="100%">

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
<summary><b>Kodi skin</b> &nbsp;<sub>Kodi 21 · LibreELEC 12</sub></summary>
<br>

| | |
|:--|:--|
| <img src="docs/screens/kodi-home.jpg" alt="Kodi home"><br><sub>**Spotlight** · the same hero as the desktop app</sub> | <img src="docs/screens/kodi-rows.jpg" alt="Kodi rows"><br><sub>**Rows** · continue watching and your shows, by remote</sub> |
| <img src="docs/screens/kodi-movies.jpg" alt="Kodi movies"><br><sub>**Poster wall** · crisp focus rings, watched ticks, ticket tags</sub> | <img src="docs/screens/kodi-info.jpg" alt="Kodi info"><br><sub>**Info page** · play, trailer, cast</sub> |

</details>

<br>

<a id="install"></a>
<img src="docs/h-install.svg" alt="03 — Install" width="100%">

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

1. Download **`skin.afterglow-x.y.z.zip`** from [Releases](https://github.com/BMKoscak/afterglow/releases/latest) and copy it to the box (USB stick, or the Samba share `\\LIBREELEC\Downloads`).
2. **Settings → System → Add-ons** → turn on **Unknown sources**.
3. **Add-ons → Install from zip file** → pick the zip → say **Yes** when Kodi asks to switch skin.
4. Add your folders as video and music sources and scan them into the library.

> [!TIP]
> For **Movies**, turn on *"Movies are in separate folders that match the movie title"* so Kodi picks up the posters and logos sitting in each folder. And turn off **Settings → Media → Videos → Show parent folder items**, or a `..` tile sits at the start of every poster wall.

<br>

<a id="your-disk"></a>
<img src="docs/h-library.svg" alt="04 — Your disk" width="100%">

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
<img src="docs/h-keys.svg" alt="05 — Controls" width="100%">

| Anywhere | | Player | | Music |
|:--|:--|:--|:--|:--|
| <kbd>←</kbd> <kbd>→</kbd> <kbd>↑</kbd> <kbd>↓</kbd> move focus | | <kbd>Space</kbd> / <kbd>K</kbd> play · pause | | <kbd>Space</kbd> play · pause |
| <kbd>Enter</kbd> open | | <kbd>←</kbd> <kbd>→</kbd> or <kbd>J</kbd> <kbd>L</kbd> ±10 s | | <kbd>J</kbd> <kbd>L</kbd> ±10 s |
| <kbd>Esc</kbd> / <kbd>Backspace</kbd> back | | <kbd>↑</kbd> <kbd>↓</kbd> volume | | media keys work too |
| <kbd>/</kbd> or <kbd>Ctrl</kbd>+<kbd>K</kbd> search | | <kbd>F</kbd> fullscreen · <kbd>M</kbd> mute | | |
| gamepad: D-pad, A, B | | <kbd>N</kbd> next episode · <kbd>S</kbd> subtitles | | |

<br>

<a id="build-it-yourself"></a>
<img src="docs/h-build.svg" alt="06 — Build it yourself" width="100%">

```bash
cd desktop
npm install
npm run dist:win     # on Windows → installer + portable .exe in desktop/dist
npm run dist:mac     # on macOS   → .dmg in desktop/dist
```

Pushing a tag like `v1.2.0` runs the [release workflow](.github/workflows/release.yml), which builds the Windows and macOS installers and the Kodi skin zip and attaches them to a GitHub release.

The Kodi skin is **generated**: the XML, textures and fonts come from two Python scripts, so layout tweaks happen in code instead of in 47 hand-edited XML files.

```bash
cd kodi
pip install pillow cairosvg
python3 tools/make_textures.py               # icons, frames, record, tonearm, logo
python3 tools/build_skin.py --gui 5.17.0     # Kodi 21; use 5.16.0 for Kodi 20
zip -r skin.afterglow.zip skin.afterglow
```

<br>

<a id="under-the-hood"></a>
<img src="docs/h-inside.svg" alt="07 — Under the hood" width="100%">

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
  skin.afterglow/     the installable skin (generated)
  tools/              make_textures.py, build_skin.py
docs/                 README art and the GitHub Pages showcase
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

<a id="license"></a>
<img src="docs/h-license.svg" alt="08 — License" width="100%">

Released under the **[MIT License](LICENSE)**: use it, change it, ship it.

The bundled fonts, [Inter Tight](https://github.com/googlefonts/inter-tight) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), are under the SIL Open Font License; their license files sit next to the fonts. Movie and show data come from [TMDB](https://www.themoviedb.org); this product uses the TMDB API but is not endorsed or certified by TMDB. ffmpeg is bundled through [ffmpeg-static](https://github.com/eugeneware/ffmpeg-static).

<br>

<div align="center">
<sub>Made in Slovenia by <a href="https://github.com/BMKoscak">BMKoscak</a> &nbsp;·&nbsp; <b>afterglow<span>.</span></b></sub>
</div>
