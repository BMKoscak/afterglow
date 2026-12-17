// Global app state and library/metadata helpers.
import { hash } from './util.js';

export const S = {
  info: null, settings: null, library: { movies: [], shows: [], tracks: [], musicVideos: [] }, meta: { movies: {}, shows: {} },
  profiles: [], profile: null, user: null, online: false, index: new Map(), albums: [], artists: [], caps: {}
};

const listeners = new Set();
export const onChange = (fn) => { listeners.add(fn); return () => listeners.delete(fn); };
export const emit = (what) => listeners.forEach(fn => fn(what));

export function mediaUrl(route, params) {
  const u = new URLSearchParams({ ...params, k: S.info.token });
  return `/${route}?${u}`;
}

export function rebuild() {
  const L = S.library;
  const idx = new Map();
  L.movies.forEach(m => idx.set(m.id, m));
  L.shows.forEach(s => { idx.set(s.id, s); s.episodes.forEach(e => idx.set(e.id, e)); });
  L.tracks.forEach(t => idx.set(t.id, t));
  L.musicVideos.forEach(v => idx.set(v.id, v));
  // albums & artists
  const albums = new Map();
  for (const t of L.tracks) {
    const artist = t.albumArtist || t.artist || 'Unknown Artist';
    const key = artist.toLowerCase() + '|' + (t.album || '').toLowerCase();
    if (!albums.has(key)) albums.set(key, { id: 'a' + hash(key).toString(36), type: 'album', title: t.album || 'Singles', artist, year: t.year, cover: t.cover, tracks: [], added: 0 });
    const a = albums.get(key);
    a.tracks.push(t);
    if (!a.cover && t.cover) a.cover = t.cover;
    if (!a.year && t.year) a.year = t.year;
    a.added = Math.max(a.added, t.added || 0);
  }
  S.albums = [...albums.values()];
  S.albums.forEach(a => { a.tracks.sort((x, y) => (x.disc || 1) - (y.disc || 1) || (x.track || 999) - (y.track || 999) || x.title.localeCompare(y.title)); idx.set(a.id, a); });
  const artists = new Map();
  for (const t of L.tracks) {
    const name = t.artist || 'Unknown Artist';
    const key = name.toLowerCase();
    if (!artists.has(key)) artists.set(key, { id: 'r' + hash(key).toString(36), type: 'artist', title: name, tracks: [], albums: new Set(), cover: null, videos: [] });
    const r = artists.get(key);
    r.tracks.push(t);
    r.albums.add(albumIdOf(t));
    if (!r.cover && t.cover) r.cover = t.cover;
  }
  for (const v of L.musicVideos) {
    const key = (v.artist || '').toLowerCase();
    if (artists.has(key)) artists.get(key).videos.push(v);
  }
  S.artists = [...artists.values()].sort((a, b) => a.title.localeCompare(b.title));
  S.artists.forEach(r => idx.set(r.id, r));
  S.index = idx;
}

export function albumIdOf(t) {
  const artist = t.albumArtist || t.artist || 'Unknown Artist';
  return 'a' + hash(artist.toLowerCase() + '|' + (t.album || '').toLowerCase()).toString(36);
}

export const byId = (id) => S.index.get(id);

export function metaOf(item) {
  if (!item) return null;
  if (item.type === 'movie') return live(S.meta.movies[item.id]);
  if (item.type === 'show') return live(S.meta.shows[item.id]);
  if (item.type === 'episode' || item.showId) return live(S.meta.shows[item.showId]);
  return null;
}
const live = (m) => (m && !m.notFound ? m : null);

export function epMeta(ep) {
  const m = live(S.meta.shows[ep.showId]);
  return m && m.seasons && m.seasons[ep.season] && m.seasons[ep.season].episodes ? m.seasons[ep.season].episodes[ep.episode] || null : null;
}

export const isEpisode = (it) => !!(it && it.showId);

export function titleOf(item) {
  const m = metaOf(item);
  if (item.type === 'episode' || isEpisode(item)) return showOf(item) ? titleOf(showOf(item)) : item.fileTitle;
  return (m && m.title) || item.title;
}
export const showOf = (ep) => byId(ep.showId);
export function epTitle(ep) {
  const m = epMeta(ep);
  return (m && m.name) || ep.fileTitle || `Episode ${ep.episode}`;
}
export const epCode = (ep) => `S${String(ep.season).padStart(2, '0')}E${String(ep.episode).padStart(2, '0')}${ep.episodeEnd ? '-E' + String(ep.episodeEnd).padStart(2, '0') : ''}`;
export function yearOf(item) { const m = metaOf(item); return (m && m.year) || item.year || ''; }

const tmdbImg = (size, p) => (p ? `/tmdbimg/${size}${p}` : null);
export function posterUrl(item, size = 'w342') {
  if (item.type === 'album' || item.type === 'track' || item.type === 'artist') return item.cover ? '/cover/' + item.cover : null;
  const m = metaOf(item);
  if (m && m.poster) return tmdbImg(size, m.poster);
  if (item.localPoster) return `/limg?id=${item.id}&kind=poster`;
  return null;
}
export function backdropUrl(item, size = 'w1280') {
  const m = metaOf(item);
  if (m && m.backdrop) return tmdbImg(size, m.backdrop);
  if (item.localBackdrop) return `/limg?id=${item.id}&kind=backdrop`;
  return null;
}
export function logoUrl(item) { const m = metaOf(item); return m && m.logo ? tmdbImg('w500', m.logo) : null; }
export function stillUrl(ep) {
  const em = epMeta(ep);
  if (em && em.still) return tmdbImg('w300', em.still);
  const show = showOf(ep);
  return show ? backdropUrl(show, 'w780') : null;
}

export function genresOf(item) { const m = metaOf(item); return (m && m.genres) || []; }

const ADULT = /^(R|NC-17|TV-MA|18|X|NR-18)$/i;
export function allowed(item) {
  if (!S.profile || !S.profile.kids) return true;
  const m = metaOf(item);
  return !(m && m.certification && ADULT.test(m.certification));
}

export const movies = () => S.library.movies.filter(allowed);
export const shows = () => S.library.shows.filter(allowed);

// ---------- user data ----------
export const prog = (id) => (S.user && S.user.progress[id]) || null;
export function progFrac(id) { const p = prog(id); return p && p.dur ? Math.min(1, p.pos / p.dur) : 0; }
export const isWatched = (id) => !!(prog(id) && prog(id).watched);
export function showWatched(show) { return show.episodes.length && show.episodes.every(e => isWatched(e.id)); }

export function nextEpisode(ep) {
  const show = showOf(ep);
  if (!show) return null;
  const i = show.episodes.findIndex(e => e.id === ep.id);
  return show.episodes[i + 1] || null;
}

// next thing to play for a show: in-progress episode, else first unwatched, else first
export function showResume(show) {
  let best = null;
  for (const e of show.episodes) {
    const p = prog(e.id);
    if (p && !p.watched && p.pos > 30 && (!best || p.updated > best.p.updated)) best = { e, p };
  }
  if (best) return best.e;
  let lastWatched = null;
  for (const e of show.episodes) { const p = prog(e.id); if (p && p.watched && (!lastWatched || p.updated > lastWatched.p.updated)) lastWatched = { e, p }; }
  if (lastWatched) { const n = nextEpisode(lastWatched.e); if (n) return n; }
  return show.episodes.find(e => !isWatched(e.id)) || show.episodes[0];
}

export function continueWatching() {
  if (!S.user) return [];
  const out = [];
  const seenShows = new Set();
  const entries = Object.entries(S.user.progress).sort((a, b) => b[1].updated - a[1].updated);
  for (const [id, p] of entries) {
    const it = byId(id);
    if (!it || it.type === 'track') continue;
    if (isEpisode(it)) {
      if (seenShows.has(it.showId)) continue;
      const show = showOf(it);
      if (!show || !allowed(show)) continue;
      if (p.watched) {
        const n = nextEpisode(it);
        if (n && !isWatched(n.id)) { out.push({ item: n, upNext: true, at: p.updated }); seenShows.add(it.showId); }
        continue;
      }
      if (p.pos < 20) continue;
      out.push({ item: it, at: p.updated });
      seenShows.add(it.showId);
    } else if (it.type === 'movie' && !p.watched && p.pos > 20 && allowed(it)) {
      out.push({ item: it, at: p.updated });
    }
    if (out.length >= 20) break;
  }
  return out;
}

export const inMyList = (id) => !!(S.user && S.user.myList.includes(id));
export async function toggleMyList(id) {
  const l = S.user.myList;
  const i = l.indexOf(id);
  if (i >= 0) l.splice(i, 1); else l.unshift(id);
  await window.ag.user.patch(S.profile.id, { myList: l });
  emit('user');
  return i < 0;
}
export const isLiked = (id) => !!(S.user && S.user.likes.includes(id));
export async function toggleLike(id) {
  const l = S.user.likes;
  const i = l.indexOf(id);
  if (i >= 0) l.splice(i, 1); else l.unshift(id);
  await window.ag.user.patch(S.profile.id, { likes: l });
  emit('user');
  return i < 0;
}

export async function saveProgress(itemId, pos, dur, watched) {
  if (!S.profile) return;
  const r = await window.ag.user.progress({ id: S.profile.id, itemId, pos, dur, watched });
  S.user.progress[itemId] = r;
}

export async function tick(itemId, kind, secs) {
  if (!S.profile || secs <= 0) return;
  const day = new Date().toISOString().slice(0, 10);
  const d = S.user.daily[day] || (S.user.daily[day] = { video: 0, music: 0 });
  d[kind === 'music' ? 'music' : 'video'] += secs;
  S.user.itemSecs[itemId] = (S.user.itemSecs[itemId] || 0) + secs;
  window.ag.user.tick({ id: S.profile.id, itemId, kind, secs });
}

export function recentlyAdded(list, n = 20) { return [...list].sort((a, b) => (b.added || 0) - (a.added || 0)).slice(0, n); }
