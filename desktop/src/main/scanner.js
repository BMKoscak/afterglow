// Library scanner: walks the media folders and builds movies / shows / tracks / music videos.
const fs = require('fs');
const fsp = fs.promises;
const path = require('path');
const crypto = require('crypto');
const P = require('./parse');

// size floors skip samples/junk; overridable for tests
const MIN_MOVIE = (process.env.AG_MIN_MB ? +process.env.AG_MIN_MB : 5) * 1024 * 1024;
const MIN_EP = (process.env.AG_MIN_MB ? +process.env.AG_MIN_MB : 2) * 1024 * 1024;
const SKIP_DIRS = /^(\$recycle\.bin|system volume information|\.trashes|\.spotlight-v100|\.fseventsd|\.ds_store|@eadir|#recycle|lost\+found|\.thumbnails)$/i;

const hid = (s) => crypto.createHash('sha1').update(s).digest('hex').slice(0, 12);

async function readdirSafe(dir) {
  try { return await fsp.readdir(dir, { withFileTypes: true }); } catch { return []; }
}

async function statSafe(p) {
  try { return await fsp.stat(p); } catch { return null; }
}

async function walk(dir, onFile, depth = 0) {
  if (depth > 8) return;
  const entries = await readdirSafe(dir);
  for (const e of entries) {
    if (e.name.startsWith('.') || SKIP_DIRS.test(e.name)) continue;
    const full = path.join(dir, e.name);
    if (e.isDirectory()) await walk(full, onFile, depth + 1);
    else if (e.isFile()) await onFile(full, e.name, dir);
  }
}

// Detect movies / tv / music folders in the root of the disk by name.
async function detectFolders(root) {
  const out = { movies: [], tv: [], music: [] };
  const entries = await readdirSafe(root);
  for (const e of entries) {
    if (!e.isDirectory() || SKIP_DIRS.test(e.name) || e.name.startsWith('.')) continue;
    const n = e.name.toLowerCase();
    const full = path.join(root, e.name);
    if (/(movie|film|filmi|kino|cinema)/.test(n)) out.movies.push(full);
    else if (/(tv|show|series|serij|serie|oddaj)/.test(n)) out.tv.push(full);
    else if (/(music|glasba|songs|audio|video ?clips|music ?videos|mp3|spot)/.test(n)) out.music.push(full);
  }
  return out;
}

async function findSubs(dir, videoBase) {
  const subs = [];
  const scan = async (d) => {
    for (const e of await readdirSafe(d)) {
      const full = path.join(d, e.name);
      if (e.isDirectory() && /^subs?$|^subtitles?$|^podnapisi$/i.test(e.name)) await scan(full);
      else if (e.isFile() && P.SUB_EXT.has(path.extname(e.name).toLowerCase())) {
        const nameBase = P.stripExt(e.name);
        // in a movie folder any sub belongs to the movie; in a shared folder require name prefix
        if (videoBase && !nameBase.toLowerCase().startsWith(videoBase.toLowerCase().slice(0, Math.min(videoBase.length, 12))) && d === dir) continue;
        const info = P.parseSubLang(e.name.replace(videoBase || '', ''));
        subs.push({ key: 'ext:' + hid(full), path: full, ...info, format: path.extname(e.name).slice(1).toLowerCase() });
      }
    }
  };
  await scan(dir);
  return subs;
}

async function scanMovies(roots, progress) {
  const movies = [];
  const addMovie = async (file, folderName, isFolder) => {
    const st = await statSafe(file);
    if (!st) return;
    const { title, year } = P.parseTitleYear(isFolder ? folderName : P.stripExt(path.basename(file)));
    const dir = path.dirname(file);
    const subs = await findSubs(dir, isFolder ? null : P.stripExt(path.basename(file)));
    const localPoster = isFolder ? await findImage(dir, ['poster', 'folder', 'cover', 'movie']) : null;
    const localBackdrop = isFolder ? await findImage(dir, ['fanart', 'backdrop', 'background']) : null;
    movies.push({ id: 'm' + hid(file), type: 'movie', title, year, file, folder: isFolder ? dir : null, size: st.size, mtime: st.mtimeMs, added: st.birthtimeMs || st.mtimeMs, subs, localPoster, localBackdrop });
    progress && progress(title);
  };

  const visit = async (dir, depth) => {
    const entries = await readdirSafe(dir);
    const videos = [];
    const dirs = [];
    for (const e of entries) {
      if (e.name.startsWith('.') || SKIP_DIRS.test(e.name)) continue;
      const full = path.join(dir, e.name);
      if (e.isDirectory()) dirs.push(e);
      else if (e.isFile() && P.VIDEO_EXT.has(path.extname(e.name).toLowerCase()) && !P.isSample(e.name)) {
        const st = await statSafe(full);
        if (st && st.size > MIN_MOVIE) videos.push({ full, name: e.name, size: st.size });
      }
    }
    if (depth > 0 && videos.length) {
      // a movie folder: biggest video is the movie; multi-part (CD1/CD2) kept as parts
      videos.sort((a, b) => b.size - a.size);
      const parts = videos.filter(v => /(cd|part|disc|pt)[\s._-]?\d/i.test(v.name));
      if (parts.length > 1 || videos.length === 1 || videos[1].size < videos[0].size * 0.4) {
        const main = parts.length > 1 ? parts.sort((a, b) => a.name.localeCompare(b.name))[0] : videos[0];
        await addMovie(main.full, path.basename(dir), true);
        if (parts.length > 1) movies[movies.length - 1].parts = parts.map(p => p.full);
        return;
      }
      // several equally big videos in one folder = a collection of loose movies
      for (const v of videos) await addMovie(v.full, null, false);
    } else if (depth === 0) {
      for (const v of videos) await addMovie(v.full, null, false);
    }
    for (const d of dirs) if (!P.isExtrasDir(d.name)) await visit(path.join(dir, d.name), depth + 1);
  };
  for (const r of roots) await visit(r, 0);
  return movies;
}

async function findImage(dir, names) {
  for (const e of await readdirSafe(dir)) {
    if (!e.isFile()) continue;
    const ext = path.extname(e.name).toLowerCase();
    if (!P.IMG_EXT.has(ext)) continue;
    const b = P.stripExt(e.name).toLowerCase();
    if (names.some(n => b === n || b.endsWith('-' + n) || b.endsWith('.' + n))) return path.join(dir, e.name);
  }
  return null;
}

async function scanShows(roots, progress) {
  const shows = new Map();
  const getShow = (key, title, year, folder) => {
    if (!shows.has(key)) shows.set(key, { id: 's' + hid(key), type: 'show', title, year, folder, episodes: [], localPoster: null, localBackdrop: null, added: 0 });
    return shows.get(key);
  };

  for (const root of roots) {
    const entries = await readdirSafe(root);
    for (const e of entries) {
      if (e.name.startsWith('.') || SKIP_DIRS.test(e.name)) continue;
      const full = path.join(root, e.name);
      if (e.isDirectory()) {
        const { title, year } = P.parseTitleYear(e.name);
        const show = getShow(full.toLowerCase(), title, year, full);
        show.localPoster = await findImage(full, ['poster', 'folder', 'cover', 'show']);
        show.localBackdrop = await findImage(full, ['fanart', 'backdrop', 'background']);
        const loose = []; // episodes with no number
        await walk(full, async (file, name, dir) => {
          if (!P.VIDEO_EXT.has(path.extname(name).toLowerCase()) || P.isSample(file)) return;
          const st = await statSafe(file);
          if (!st || st.size < MIN_EP) return;
          const rel = path.relative(full, dir);
          const folderSeason = rel ? rel.split(path.sep).map(P.seasonFromFolder).filter(n => n !== null).pop() : null;
          const ep = P.parseEpisode(name);
          const rec = { file, size: st.size, mtime: st.mtimeMs, added: st.birthtimeMs || st.mtimeMs, dir };
          if (ep && ep.episode != null && (ep.season != null || folderSeason != null || !/^\d{3,4}$/.test(String(ep.episode)))) {
            let season = ep.season != null ? ep.season : (folderSeason != null ? folderSeason : 1);
            let episode = ep.episode;
            // "101" style numbering with no season anywhere -> 1x01
            if (ep.season == null && episode >= 100 && episode < 3000 && (folderSeason == null || Math.floor(episode / 100) === folderSeason)) { season = Math.floor(episode / 100); episode = episode % 100; }
            show.episodes.push({ ...rec, season, episode, episodeEnd: ep.episodeEnd, fileTitle: ep.title });
          } else {
            loose.push({ ...rec, season: folderSeason != null ? folderSeason : 1, name });
          }
          progress && progress(title);
        });
        // number loose files sequentially per season folder
        const bySeason = {};
        for (const l of loose) (bySeason[l.season] = bySeason[l.season] || []).push(l);
        for (const [s, list] of Object.entries(bySeason)) {
          list.sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
          const used = new Set(show.episodes.filter(x => x.season === +s).map(x => x.episode));
          let n = 1;
          for (const l of list) {
            while (used.has(n)) n++;
            show.episodes.push({ file: l.file, size: l.size, mtime: l.mtime, added: l.added, dir: l.dir, season: +s, episode: n, fileTitle: P.tidy(P.stripExt(l.name)) });
            used.add(n);
          }
        }
      } else if (e.isFile() && P.VIDEO_EXT.has(path.extname(e.name).toLowerCase())) {
        const ep = P.parseEpisode(e.name);
        if (!ep || !ep.show) continue;
        const { title, year } = P.parseTitleYear(ep.show);
        const st = await statSafe(full);
        const show = getShow('loose:' + title.toLowerCase(), title, year, null);
        show.episodes.push({ file: full, size: st.size, mtime: st.mtimeMs, added: st.birthtimeMs || st.mtimeMs, dir: root, season: ep.season || 1, episode: ep.episode, episodeEnd: ep.episodeEnd, fileTitle: ep.title });
      }
    }
  }

  const out = [];
  for (const show of shows.values()) {
    if (!show.episodes.length) continue;
    show.episodes.sort((a, b) => a.season - b.season || a.episode - b.episode);
    for (const ep of show.episodes) {
      ep.id = 'e' + hid(ep.file);
      ep.showId = show.id;
      ep.subs = await findSubs(ep.dir, P.stripExt(path.basename(ep.file)));
      delete ep.dir;
    }
    show.added = Math.max(...show.episodes.map(e => e.added || 0));
    show.seasons = [...new Set(show.episodes.map(e => e.season))].sort((a, b) => a - b);
    out.push(show);
  }
  return out;
}

async function scanMusic(roots, coverDir, previous, progress) {
  let mm = null;
  try { mm = require('music-metadata'); } catch (e) { console.warn('music-metadata unavailable', e.message); }
  const prevByFile = new Map((previous || []).map(t => [t.file, t]));
  const tracks = [];
  const musicVideos = [];
  const coverByDir = new Map();
  fs.mkdirSync(coverDir, { recursive: true });

  const dirCover = async (dir) => {
    if (coverByDir.has(dir)) return coverByDir.get(dir);
    const img = await findImage(dir, ['cover', 'folder', 'front', 'album', 'albumart', 'albumartsmall']);
    let result = null;
    if (img) {
      const name = hid(img) + path.extname(img).toLowerCase();
      const dest = path.join(coverDir, name);
      if (!fs.existsSync(dest)) { try { await fsp.copyFile(img, dest); } catch { /* ignore */ } }
      result = name;
    }
    coverByDir.set(dir, result);
    return result;
  };

  for (const root of roots) {
    await walk(root, async (file, name, dir) => {
      const ext = path.extname(name).toLowerCase();
      if (P.VIDEO_EXT.has(ext)) {
        const st = await statSafe(file);
        if (!st) return;
        const parent = path.basename(dir);
        const { artist, title } = P.parseMusicVideo(name, dir === root ? null : parent);
        musicVideos.push({ id: 'v' + hid(file), type: 'musicvideo', title, artist, file, size: st.size, mtime: st.mtimeMs, added: st.birthtimeMs || st.mtimeMs, subs: [] });
        return;
      }
      if (!P.AUDIO_EXT.has(ext)) return;
      const st = await statSafe(file);
      if (!st) return;
      const prev = prevByFile.get(file);
      if (prev && prev.mtime === st.mtimeMs && prev.size === st.size) { tracks.push(prev); return; }

      const fallback = P.parseTrackFile(name);
      const rel = path.relative(root, dir).split(path.sep).filter(Boolean);
      const t = {
        id: 't' + hid(file), type: 'track', file, size: st.size, mtime: st.mtimeMs, added: st.birthtimeMs || st.mtimeMs,
        title: fallback.title, artist: fallback.artist || (rel.length >= 2 ? rel[rel.length - 2] : rel[0]) || 'Unknown Artist',
        album: rel.length >= 1 ? rel[rel.length - 1] : 'Singles', albumArtist: null, track: fallback.track, disc: fallback.disc, year: null, genre: null, duration: null, cover: null
      };
      if (mm) {
        try {
          const md = await mm.parseFile(file, { duration: true, skipCovers: coverByDir.has(dir + '#embedded') });
          const c = md.common;
          if (c.title) t.title = c.title;
          if (c.artist) t.artist = c.artist;
          if (c.album) t.album = c.album;
          if (c.albumartist) t.albumArtist = c.albumartist;
          if (c.track && c.track.no) t.track = c.track.no;
          if (c.disk && c.disk.no) t.disc = c.disk.no;
          if (c.year) t.year = c.year;
          if (c.genre && c.genre.length) t.genre = c.genre[0];
          if (md.format && md.format.duration) t.duration = md.format.duration;
          if (md.format) t.codec = md.format.codec || md.format.container;
          const pic = c.picture && c.picture[0];
          if (pic) {
            const key = hid((t.albumArtist || t.artist) + '|' + t.album);
            const extn = /png/i.test(pic.format) ? '.png' : '.jpg';
            const dest = path.join(coverDir, key + extn);
            if (!fs.existsSync(dest)) await fsp.writeFile(dest, pic.data);
            t.cover = key + extn;
            coverByDir.set(dir + '#embedded', t.cover);
          } else if (coverByDir.has(dir + '#embedded')) {
            t.cover = coverByDir.get(dir + '#embedded');
          }
        } catch { /* unreadable tags -> fallback names */ }
      }
      if (!t.cover) t.cover = await dirCover(dir);
      tracks.push(t);
      progress && progress(t.title);
    });
  }
  // propagate album covers to tracks of the same album missing one
  const albumCover = new Map();
  for (const t of tracks) if (t.cover) albumCover.set((t.albumArtist || t.artist) + '|' + t.album, t.cover);
  for (const t of tracks) if (!t.cover) t.cover = albumCover.get((t.albumArtist || t.artist) + '|' + t.album) || null;
  return { tracks, musicVideos };
}

async function scanLibrary(folders, opts) {
  const { coverDir, previous, onProgress } = opts;
  let count = 0;
  const tick = (phase) => (current) => { count++; if (onProgress && count % 3 === 0) onProgress({ phase, count, current }); };
  onProgress && onProgress({ phase: 'movies', count, current: '' });
  const movies = await scanMovies(folders.movies || [], tick('movies'));
  onProgress && onProgress({ phase: 'tv', count, current: '' });
  const shows = await scanShows(folders.tv || [], tick('tv'));
  onProgress && onProgress({ phase: 'music', count, current: '' });
  const { tracks, musicVideos } = await scanMusic(folders.music || [], coverDir, previous && previous.tracks, tick('music'));
  return { movies, shows, tracks, musicVideos, scannedAt: Date.now() };
}

module.exports = { scanLibrary, detectFolders, hid };
