// Small JSON persistence layer: settings, library cache, metadata cache, profiles and per-profile data.
const fs = require('fs');
const path = require('path');

class JsonFile {
  constructor(file, defaults) {
    this.file = file;
    this.data = defaults;
    this.timer = null;
    try {
      const raw = fs.readFileSync(file, 'utf8');
      this.data = Object.assign(Array.isArray(defaults) ? [] : {}, defaults, JSON.parse(raw));
    } catch { /* first run */ }
  }
  save(immediate = false) {
    clearTimeout(this.timer);
    const write = () => {
      try {
        fs.mkdirSync(path.dirname(this.file), { recursive: true });
        const tmp = this.file + '.tmp';
        fs.writeFileSync(tmp, JSON.stringify(this.data));
        fs.renameSync(tmp, this.file);
      } catch (e) { console.error('save failed', this.file, e.message); }
    };
    if (immediate) write(); else this.timer = setTimeout(write, 400);
  }
}

const COLORS = ['#FF6A3D', '#F2F0EC', '#5B8CFF', '#FFB23D', '#3DDC97', '#FF5A78', '#B9A6FF'];
// colours from the first (neon) design, mapped onto the Late Show palette
const OLD_COLORS = { '#ff2e88': '#FF6A3D', '#00e5ff': '#F2F0EC', '#b14cff': '#B9A6FF', '#ffb300': '#FFB23D', '#39ff88': '#3DDC97', '#ff5c3a': '#FF5A78', '#4d7cff': '#5B8CFF' };
const OLD_ACCENTS = { magenta: 'ember', cyan: 'signal', violet: 'rose', amber: 'sodium', toxic: 'mint' };
const AVATARS = ['spark', 'wave', 'orbit', 'bolt', 'moon', 'flame', 'prism'];

function createStore(dir) {
  fs.mkdirSync(dir, { recursive: true });
  const settings = new JsonFile(path.join(dir, 'settings.json'), {
    root: null,
    folders: { movies: [], tv: [], music: [] },
    tmdbKey: '',
    tmdbLanguage: 'en-US',
    accent: 'ember',
    autoplayNext: true,
    heroTrailers: true,
    animations: 'full',
    subtitleStyle: { size: 100, color: '#ffffff', background: 'shadow', font: 'sans' },
    preferredAudioLang: 'en',
    preferredSubLang: '',
    onboarded: false
  });
  const library = new JsonFile(path.join(dir, 'library.json'), { movies: [], shows: [], tracks: [], musicVideos: [], scannedAt: null });
  const meta = new JsonFile(path.join(dir, 'meta.json'), { movies: {}, shows: {}, overrides: {} });
  const profiles = new JsonFile(path.join(dir, 'profiles.json'), { list: [] });
  let migrated = false;
  for (const p of profiles.data.list) { const c = OLD_COLORS[(p.color || '').toLowerCase()]; if (c) { p.color = c; migrated = true; } }
  if (migrated) profiles.save();
  if (OLD_ACCENTS[settings.data.accent]) { settings.data.accent = OLD_ACCENTS[settings.data.accent]; settings.save(); }
  const userCache = new Map();

  function user(id) {
    if (!userCache.has(id)) {
      userCache.set(id, new JsonFile(path.join(dir, 'users', id + '.json'), {
        progress: {},      // itemId -> { pos, dur, updated, watched }
        myList: [],        // itemIds (movies / shows)
        playlists: [],     // { id, name, trackIds, created }
        likes: [],         // track ids
        daily: {},         // 'YYYY-MM-DD' -> { video: secs, music: secs }
        itemSecs: {},      // itemId -> seconds played
        plays: {},         // trackId -> play count
        recentMusic: []    // track ids, most recent first
      }));
    }
    return userCache.get(id);
  }

  function createProfile({ name, color, avatar, kids }) {
    const id = 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    const n = profiles.data.list.length;
    const p = { id, name: name || 'Viewer', color: color || COLORS[n % COLORS.length], avatar: avatar || AVATARS[n % AVATARS.length], kids: !!kids, created: Date.now() };
    profiles.data.list.push(p);
    profiles.save();
    return p;
  }

  return { settings, library, meta, profiles, user, createProfile, COLORS, AVATARS, dir };
}

module.exports = { createStore };
