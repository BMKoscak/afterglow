// Afterglow renderer entry: boot, router, profiles, onboarding, search, global actions.
import { S, rebuild, onChange, emit, byId, titleOf, yearOf, metaOf, posterUrl, isEpisode, showOf, showResume, isWatched, saveProgress, toggleMyList, inMyList, toggleLike, movies, shows, allowed } from './state.js';
import { $, $$, esc, icon, el, toast, debounce, wireImages } from './util.js';
import { A, posterCard, wideCard, albumCard, artistCard, trackRow, enhance } from './components.js';
import * as V from './views.js';
import { playVideo, playerOpen } from './player.js';
import { playTracks, enqueue, renderMini, currentTrack } from './music.js';
import { onBack, pushKeys, setFocus } from './nav.js';

const views = {
  home: V.home, movies: () => V.catalog('movies'), shows: () => V.catalog('shows'), music: V.music, mylist: V.mylist,
  detail: V.detail, album: V.album, artist: V.artist, playlist: V.playlist, stats: V.stats, settings: V.settings
};
const stack = [];
let current = null; // { name, params, cleanup, page }
let dirty = false;

// ---------------- boot ----------------
async function boot() {
  S.info = await window.ag.info();
  document.body.classList.add('platform-' + S.info.platform);
  const probe = document.createElement('video');
  S.caps = {
    hevc: !!(probe.canPlayType('video/mp4; codecs="hvc1.1.6.L120.90"') || probe.canPlayType('video/mp4; codecs="hev1.1.6.L120.90"')),
    av1: !!probe.canPlayType('video/mp4; codecs="av01.0.05M.08"')
  };
  const [settings, library, meta, profiles] = await Promise.all([window.ag.settings.get(), window.ag.library.get(), window.ag.meta.get(), window.ag.profiles.list()]);
  Object.assign(S, { settings, library, meta, profiles });
  document.body.dataset.accent = settings.accent || 'ember';
  document.body.classList.toggle('reduced', settings.animations === 'reduced');
  rebuild();
  setOnline(S.info.online);
  wireEvents();
  await new Promise(r => setTimeout(r, 900));
  if (!settings.onboarded || !profiles.length) onboarding();
  else if (profiles.length === 1 && !profiles[0].kids && localStorage.getItem('ag.autoProfile') !== '0') await enterProfile(profiles[0], null);
  else profilePicker();
  document.body.classList.remove('booting');
}

function setOnline(on) {
  S.online = on;
  const d = $('#disk-status');
  d.classList.toggle('online', on);
  d.classList.toggle('offline', !on);
  $('span', d).textContent = on ? 'Disk connected' : 'Disk offline';
}

// ---------------- router ----------------
function go(name, params = {}, opts = {}) {
  if (!views[name]) { if (name === 'profiles') return profilePicker(); return; }
  if (current && !opts.replace) stack.push({ name: current.name, params: current.params, scroll: $('#view').scrollTop });
  render(name, params, opts.scroll || 0);
}

function back() {
  if (!stack.length) return;
  const prev = stack.pop();
  render(prev.name, prev.params, prev.scroll, true);
}

function render(name, params, scroll = 0, isBack = false) {
  const view = $('#view');
  if (current && current.cleanup) current.cleanup();
  const { page, cleanup } = views[name](params);
  page.classList.add('page-enter');
  view.style.scrollBehavior = 'auto';
  view.replaceChildren(page);
  view.scrollTop = scroll;
  view.style.scrollBehavior = '';
  current = { name, params, cleanup, page };
  dirty = false;
  $('#topbar').classList.remove('hidden');
  updateNav(name);
  updateTopbar();
}

function updateNav(name) {
  const map = { detail: null, album: 'music', artist: 'music', playlist: 'music' };
  const key = name in map ? map[name] : name;
  $$('#topbar .nav-link, #topbar .icon-btn[data-go]').forEach(a => a.classList.toggle('active', a.dataset.go === key && a.closest('.links, .actions')));
  const active = $(`.links .nav-link[data-go="${key}"]`);
  const ink = $('.nav-ink');
  if (active) { ink.style.left = active.offsetLeft + 12 + 'px'; ink.style.width = active.offsetWidth - 24 + 'px'; ink.style.opacity = 1; }
  else ink.style.opacity = 0;
}

function updateTopbar() { $('#topbar').classList.toggle('solid', $('#view').scrollTop > 30 || !['home', 'detail', 'album', 'artist', 'playlist'].includes(current && current.name)); }

const refresh = debounce(() => {
  if (!current || !S.profile) return;
  if (document.querySelector('.hero-trailer.on') || document.querySelector('.modal-wrap') || document.activeElement?.tagName === 'INPUT') { dirty = true; return; }
  render(current.name, current.params, $('#view').scrollTop);
}, 1200);

// ---------------- events ----------------
function wireEvents() {
  $('#view').addEventListener('scroll', updateTopbar, { passive: true });
  window.ag.library.onUpdated((lib) => { S.library = lib; rebuild(); refresh(); });
  window.ag.meta.onUpdated((meta) => { S.meta = meta; refresh(); });
  window.ag.library.onOnline(setOnline);
  window.ag.library.onProgress((p) => {
    const bar = $('#scanbar');
    if (p.phase === 'done' || p.phase === 'error') { bar.classList.add('hidden'); if (p.phase === 'done' && S.profile) toast('Library updated', 'check'); return; }
    bar.classList.remove('hidden');
    $('.scan-text', bar).textContent = `Scanning ${p.phase === 'tv' ? 'TV shows' : p.phase}… ${p.count || 0} found${p.current ? ' · ' + p.current : ''}`;
    const orb = $('.scan-orb b'); if (orb) orb.textContent = p.count || 0;
    const lbl = $('.scan-phase'); if (lbl) lbl.textContent = `Scanning ${p.phase === 'tv' ? 'TV shows' : p.phase}${p.current ? ' · ' + p.current : ''}`;
  });
  window.ag.meta.onProgress((p) => {
    const bar = $('#scanbar');
    if (p.error) { bar.classList.add('hidden'); if (/401/.test(p.error)) toast('TMDB key rejected — check Settings → Metadata', 'x'); return; }
    if (p.done >= p.total) { bar.classList.add('hidden'); return; }
    bar.classList.remove('hidden');
    $('.scan-text', bar).textContent = `Fetching artwork ${p.done}/${p.total} · ${p.current}`;
  });
  onChange((what) => {
    if (what === 'user' && current && !playerOpen()) refresh();
    if (what === 'music' && current) V.markPlaying(current.page);
  });

  document.addEventListener('click', onClick);
  document.addEventListener('contextmenu', onContext);
  $('#btn-search').addEventListener('click', openSearch);
  $('#btn-profile').addEventListener('click', profilePicker);
  onBack(() => {
    if (document.querySelector('.modal-wrap')) return closeModal();
    if (!$('#search').classList.contains('hidden')) return closeSearch();
    back();
  });
  pushKeys((e) => {
    if (((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') || (e.key === '/' && !/^(INPUT|TEXTAREA)$/.test(document.activeElement?.tagName))) {
      if (playerOpen()) return false;
      openSearch(); return true;
    }
    return false;
  });
  window.addEventListener('resize', () => current && updateNav(current.name));
}

async function onClick(e) {
  const t = e.target;
  if (t.closest('#player, #miniplayer, #nowplaying')) return;
  const q = (sel) => t.closest(sel);
  let n;
  if ((n = q('[data-scroll]'))) { const tr = n.parentElement.querySelector('.row-track'); tr.scrollBy({ left: +n.dataset.scroll * tr.clientWidth * 0.8, behavior: 'smooth' }); return; }
  if ((n = q('[data-like]'))) { e.stopPropagation(); const on = await toggleLike(n.dataset.like); n.classList.toggle('on', on); n.innerHTML = icon(on ? 'heart-f' : 'heart'); toast(on ? 'Added to Liked Songs' : 'Removed from Liked Songs', 'heart'); renderMini(); return; }
  if ((n = q('[data-play]'))) { e.stopPropagation(); if (q('#search')) closeSearch(); return playItem(n.dataset.play); }
  if ((n = q('[data-mylist]'))) {
    const on = await toggleMyList(n.dataset.mylist);
    n.classList.toggle('on', on); n.innerHTML = icon(on ? 'check' : 'plus');
    n.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.35)' }, { transform: 'scale(1)' }], { duration: 450, easing: 'cubic-bezier(.34,1.56,.64,1)' });
    toast(on ? 'Added to My List' : 'Removed from My List', on ? 'check' : 'x');
    return;
  }
  if ((n = q('[data-open]'))) { if (q('#search')) closeSearch(); return openItem(n.dataset.open, n); }
  if ((n = q('[data-go]'))) { if (q('#search')) closeSearch(); const name = n.dataset.go; if (name === 'profiles') return profilePicker(); stack.length = 0; return go(name, {}, { replace: true }); }
  if (q('[data-back]')) return back();
  if ((n = q('[data-trailer]'))) return trailerModal(n.dataset.trailer);
  if ((n = q('[data-restart]'))) return playVideo(byId(n.dataset.restart), { fromStart: true });
  if ((n = q('[data-togglewatched]'))) {
    const it = byId(n.dataset.togglewatched);
    const w = isWatched(it.id);
    const d = (S.user.progress[it.id] || {}).dur || (metaOf(it) || {}).runtime * 60 || 1;
    await saveProgress(it.id, w ? 0 : d, d, !w);
    toast(w ? 'Marked as unwatched' : 'Marked as watched', 'check');
    emit('user');
    return;
  }
  if ((n = q('[data-fixmatch]'))) return fixMatchModal(byId(n.dataset.fixmatch));
  if ((n = q('[data-reveal]'))) return window.ag.reveal(n.dataset.reveal);
  if ((n = q('[data-shuffle]'))) { const tr = tracksOf(n.dataset.shuffle); return playTracks(tr, Math.floor(Math.random() * tr.length), { shuffle: true }); }
  if (q('[data-shuffle-all]')) return playTracks(S.library.tracks, Math.floor(Math.random() * S.library.tracks.length), { shuffle: true });
  if ((n = q('[data-queue]'))) return enqueue(tracksOf(n.dataset.queue));
  if ((n = q('[data-addpl]'))) return addToPlaylistModal(tracksOf(n.dataset.addpl));
  if (q('[data-newpl]')) return playlistNameModal(null);
  if ((n = q('[data-renamepl]'))) return playlistNameModal(S.user.playlists.find(p => p.id === n.dataset.renamepl));
  if ((n = q('[data-delpl]'))) {
    S.user.playlists = S.user.playlists.filter(p => p.id !== n.dataset.delpl);
    await window.ag.user.patch(S.profile.id, { playlists: S.user.playlists });
    toast('Playlist deleted', 'trash');
    return back();
  }
  if ((n = q('[data-playlist-play]'))) return playTracks(S.user.likes.map(byId).filter(Boolean), 0, { shuffle: false });
  if ((n = q('.trk[data-track]'))) {
    const list = n.closest('.tracks')?._list || [byId(n.dataset.track)];
    const i = list.findIndex(x => x.id === n.dataset.track);
    return playTracks(list, Math.max(0, i), { shuffle: false });
  }
}

function onContext(e) {
  const row = e.target.closest('.trk[data-track]');
  if (!row) return;
  e.preventDefault();
  const t = byId(row.dataset.track);
  const albumId = S.albums.find(a => a.tracks.includes(t))?.id;
  const artistId = S.artists.find(a => a.title === t.artist)?.id;
  const m = modal(`<h2 style="margin-bottom:6px">${esc(t.title)}</h2><p style="color:var(--muted);margin-bottom:18px">${esc(t.artist)} · ${esc(t.album || '')}</p>
    <div style="display:flex;flex-direction:column;gap:4px">
      <button class="p-opt" data-x="next">${icon('next')} Play next</button>
      <button class="p-opt" data-x="queue">${icon('queue')} Add to queue</button>
      <button class="p-opt" data-x="pl">${icon('plus')} Add to playlist</button>
      ${albumId ? `<button class="p-opt" data-x="album">${icon('music')} Go to album</button>` : ''}
      ${artistId ? `<button class="p-opt" data-x="artist">${icon('star')} Go to artist</button>` : ''}
      ${current && current.name === 'playlist' ? `<button class="p-opt" data-x="rm">${icon('trash')} Remove from this playlist</button>` : ''}
    </div>`);
  m.addEventListener('click', async (ev) => {
    const b = ev.target.closest('[data-x]');
    if (!b) return;
    const x = b.dataset.x;
    closeModal();
    if (x === 'next') enqueue([t], true);
    if (x === 'queue') enqueue([t]);
    if (x === 'pl') addToPlaylistModal([t]);
    if (x === 'album') go('album', { id: albumId });
    if (x === 'artist') go('artist', { id: artistId });
    if (x === 'rm') {
      const pl = S.user.playlists.find(p => p.id === current.params.id);
      pl.trackIds = pl.trackIds.filter(id => id !== t.id);
      await window.ag.user.patch(S.profile.id, { playlists: S.user.playlists });
      render('playlist', current.params, $('#view').scrollTop);
    }
  });
}

function tracksOf(id) {
  const it = byId(id);
  if (it && it.type === 'album') return it.tracks;
  if (it && it.type === 'artist') return it.tracks;
  if (it && it.type === 'track') return [it];
  const pl = S.user.playlists.find(p => p.id === id);
  if (pl) return pl.trackIds.map(byId).filter(Boolean);
  return [];
}

export function openItem(id, srcEl) {
  const it = byId(id);
  const pl = !it && S.user.playlists.find(p => p.id === id);
  if (pl) return go('playlist', { id });
  if (!it) return;
  if (it.type === 'album') return go('album', { id });
  if (it.type === 'artist') return go('artist', { id });
  if (it.type === 'track' || it.type === 'musicvideo') return playItem(id);
  if (isEpisode(it)) return go('detail', { id: it.showId, season: it.season });
  // shared-element poster flight from the card into the detail page
  const img = srcEl && srcEl.querySelector('.art img');
  const from = img && img.getBoundingClientRect();
  go('detail', { id });
  if (from && from.width && S.settings.animations !== 'reduced') {
    const target = $('#view .detail-poster');
    if (!target) return;
    const to = target.getBoundingClientRect();
    if (!to.width) return;
    const ghost = el(`<img src="${img.src}" style="position:fixed;z-index:60;left:${from.left}px;top:${from.top}px;width:${from.width}px;height:${from.height}px;border-radius:14px;object-fit:cover;box-shadow:0 30px 80px rgba(0,0,0,.7);pointer-events:none">`);
    document.body.appendChild(ghost);
    target.style.animation = 'none';
    target.style.opacity = '0';
    ghost.animate([
      { left: from.left + 'px', top: from.top + 'px', width: from.width + 'px', height: from.height + 'px' },
      { left: to.left + 'px', top: to.top + 'px', width: to.width + 'px', height: to.height + 'px', borderRadius: '16px' }
    ], { duration: 650, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'forwards' }).onfinish = () => { target.style.opacity = '1'; ghost.remove(); };
  }
}

export function playItem(id) {
  const it = byId(id);
  const pl = !it && S.user.playlists.find(p => p.id === id);
  if (pl) return playTracks(tracksOf(id), 0, { shuffle: false });
  if (!it) return;
  if (it.type === 'movie') return playVideo(it);
  if (it.type === 'show') return playVideo(showResume(it));
  if (isEpisode(it)) return playVideo(it);
  if (it.type === 'musicvideo') {
    const same = S.library.musicVideos.filter(v => v.artist === it.artist && v.id !== it.id);
    return playVideo(it, { queue: same, fromStart: true });
  }
  if (it.type === 'album' || it.type === 'artist') return playTracks(it.tracks, 0, { shuffle: false });
  if (it.type === 'track') {
    const album = S.albums.find(a => a.tracks.includes(it));
    return playTracks(album ? album.tracks : [it], album ? album.tracks.indexOf(it) : 0, { shuffle: false });
  }
}

// ---------------- modals ----------------
function modal(inner, cls = '') {
  closeModal();
  const w = el(`<div class="modal-wrap"><div class="modal ${cls}"><button class="icon-btn x" data-close>${icon('x')}</button>${inner}</div></div>`);
  w.addEventListener('click', (e) => { if (e.target === w || e.target.closest('[data-close]')) closeModal(); });
  $('#modal-root').appendChild(w);
  setTimeout(() => { const f = w.querySelector('input, [data-x], .btn'); if (f && f.tagName === 'INPUT') f.focus(); }, 60);
  return w;
}
function closeModal() {
  const w = $('#modal-root .modal-wrap');
  if (!w) return;
  w.style.transition = 'opacity .25s'; w.style.opacity = '0';
  setTimeout(() => w.remove(), 250);
  if (dirty) refresh();
}

function trailerModal(key) {
  modal(`<iframe class="trailer-frame" src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(key)}?autoplay=1&rel=0&modestbranding=1&origin=${encodeURIComponent(location.origin)}" allow="autoplay; encrypted-media; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>`, 'wide');
}

function fixMatchModal(item) {
  const kind = item.type === 'show' ? 'tv' : 'movie';
  const m = modal(`<h2>Fix match</h2><p style="color:var(--muted);margin:-10px 0 18px;font-size:14px;font-family:var(--mono)">${esc(item.folder || item.file)}</p>
    <div style="display:flex;gap:10px"><input class="input" data-q value="${esc(item.title)}"><input class="input" data-y value="${esc(item.year || '')}" placeholder="Year" style="width:100px"><button class="btn btn-neon btn-sm" data-x="search" style="height:48px">${icon('search')}</button></div>
    <div class="match-list"></div>`);
  const search = async () => {
    const list = $('.match-list', m);
    list.innerHTML = '<div style="padding:20px;color:var(--muted)">Searching…</div>';
    const r = await window.ag.tmdb.search({ kind, query: $('[data-q]', m).value, year: $('[data-y]', m).value });
    if (r.error) { list.innerHTML = `<div style="padding:20px;color:#ff8a8a">${esc(r.error === 'No TMDB key' ? 'Add your TMDB key in Settings → Metadata first.' : r.error)}</div>`; return; }
    list.innerHTML = r.length ? r.map(x => `<button class="match-item" data-tid="${x.id}">${x.poster ? `<img src="/tmdbimg/w154${x.poster}">` : '<div class="noimg"></div>'}<div><b>${esc(x.title)}</b> <span style="color:var(--muted)">${esc(x.year)}</span><p>${esc(x.overview)}</p></div></button>`).join('') : '<div style="padding:20px;color:var(--muted)">No results</div>';
  };
  m.addEventListener('click', async (e) => {
    if (e.target.closest('[data-x=search]')) return search();
    const b = e.target.closest('[data-tid]');
    if (b) {
      b.style.opacity = .5;
      const r = await window.ag.tmdb.match({ itemId: item.id, tmdbId: +b.dataset.tid });
      if (r.ok) { closeModal(); toast('Match updated', 'check'); } else toast(r.error, 'x');
    }
  });
  m.addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.matches('input')) { e.stopPropagation(); search(); } });
  search();
}

function addToPlaylistModal(tracks) {
  const m = modal(`<h2>Add to playlist</h2><p style="color:var(--muted);margin:-10px 0 16px">${tracks.length} song${tracks.length === 1 ? '' : 's'}</p>
    <div style="display:flex;flex-direction:column;gap:4px">${S.user.playlists.map(p => `<button class="p-opt" data-pl="${p.id}">${icon('list')} ${esc(p.name)} <small>${p.trackIds.length} songs</small></button>`).join('')}
    <button class="p-opt" data-x="new" style="color:var(--a3)">${icon('plus')} New playlist…</button></div>`);
  m.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-pl]');
    if (b) {
      const pl = S.user.playlists.find(p => p.id === b.dataset.pl);
      pl.trackIds = [...new Set([...pl.trackIds, ...tracks.map(t => t.id)])];
      await window.ag.user.patch(S.profile.id, { playlists: S.user.playlists });
      closeModal(); toast(`Added to ${pl.name}`, 'check');
    }
    if (e.target.closest('[data-x=new]')) playlistNameModal(null, tracks);
  });
}

function playlistNameModal(pl, tracks = []) {
  const m = modal(`<h2>${pl ? 'Rename playlist' : 'New playlist'}</h2><div class="field"><label>Name</label><input class="input" data-name value="${esc(pl ? pl.name : '')}" placeholder="Late night drive" maxlength="60"></div>
    <div class="modal-actions"><button class="btn btn-ghost btn-sm" data-close>Cancel</button><button class="btn btn-neon btn-sm" data-x="ok">${pl ? 'Save' : 'Create'}</button></div>`);
  const ok = async () => {
    const name = $('[data-name]', m).value.trim() || 'My playlist';
    if (pl) pl.name = name;
    else S.user.playlists.push({ id: 'pl' + Date.now().toString(36), name, trackIds: tracks.map(t => t.id), created: Date.now() });
    await window.ag.user.patch(S.profile.id, { playlists: S.user.playlists });
    closeModal();
    toast(pl ? 'Renamed' : `Created “${name}”`, 'check');
    if (current) render(current.name, current.params, $('#view').scrollTop);
  };
  m.addEventListener('click', (e) => { if (e.target.closest('[data-x=ok]')) ok(); });
  m.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.stopPropagation(); ok(); } });
}

// ---------------- profiles ----------------
function avatarHtml(p, size = 26) { return `<svg style="font-size:${size}px"><use href="#av-${p.avatar}"/></svg>`; }

function profilePicker() {
  if (current && current.cleanup) current.cleanup();
  current = null; stack.length = 0;
  $('#topbar').classList.add('hidden');
  $('#miniplayer').classList.add('hidden');
  document.body.classList.remove('has-mini');
  const page = el(`<div class="profiles"><h1>Who's watching?</h1><div class="prof-list"></div><button class="btn btn-ghost manage" data-manage>${icon('edit')} Manage profiles</button></div>`);
  const draw = () => {
    $('.prof-list', page).innerHTML = S.profiles.map((p, i) => `<div class="prof" data-pid="${p.id}" style="--i:${i};--pc:${p.color}" tabindex="-1"><div class="pav" style="background:linear-gradient(145deg, ${p.color}, ${p.color}55)">${avatarHtml(p, 76)}<div class="edit-o">${icon('edit')}</div></div><b>${esc(p.name)}${p.kids ? ' <small style="color:var(--a3)">KIDS</small>' : ''}</b></div>`).join('') +
      (S.profiles.length < 7 ? `<div class="prof add" data-addprof style="--i:${S.profiles.length}" tabindex="-1"><div class="pav">${icon('plus')}</div><b>Add profile</b></div>` : '');
  };
  draw();
  page.addEventListener('click', (e) => {
    if (e.target.closest('[data-manage]')) { page.classList.toggle('editing'); $('[data-manage]', page).innerHTML = page.classList.contains('editing') ? `${icon('check')} Done` : `${icon('edit')} Manage profiles`; return; }
    if (e.target.closest('[data-addprof]')) return editProfile(null, () => draw());
    const p = e.target.closest('[data-pid]');
    if (!p) return;
    const prof = S.profiles.find(x => x.id === p.dataset.pid);
    if (page.classList.contains('editing')) return editProfile(prof, () => draw());
    localStorage.setItem('ag.autoProfile', S.profiles.length === 1 ? '1' : '0');
    enterProfile(prof, $('.pav', p));
  });
  $('#view').replaceChildren(page);
  setTimeout(() => setFocus($('.prof', page), false), 900);
}

async function enterProfile(prof, avatarEl) {
  S.profile = prof;
  S.user = await window.ag.user.get(prof.id);
  localStorage.setItem('ag.lastProfile', prof.id);
  const btn = $('#btn-profile');
  btn.style.background = `linear-gradient(145deg, ${prof.color}, ${prof.color}66)`;
  btn.innerHTML = avatarHtml(prof, 22);
  if (avatarEl && S.settings.animations !== 'reduced') {
    const r = avatarEl.getBoundingClientRect();
    const z = el(`<div class="prof-zoom" style="left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px;background:${prof.color};box-shadow:0 0 80px ${prof.color}"></div>`);
    document.body.appendChild(z);
    requestAnimationFrame(() => requestAnimationFrame(() => {
      const s = Math.hypot(innerWidth, innerHeight) * 1.2;
      Object.assign(z.style, { left: (innerWidth - s) / 2 + 'px', top: (innerHeight - s) / 2 + 'px', width: s + 'px', height: s + 'px', borderRadius: '50%', opacity: '1' });
    }));
    await new Promise(r => setTimeout(r, 700));
    stack.length = 0;
    current = null;
    go('home');
    renderMini();
    z.style.transition = 'opacity .7s ease';
    z.style.opacity = '0';
    setTimeout(() => z.remove(), 750);
  } else {
    stack.length = 0; current = null;
    go('home');
    renderMini();
  }
  if (currentTrack()) renderMini();
}

function editProfile(prof, after) {
  const COLORS = ['#FF6A3D', '#F2F0EC', '#5B8CFF', '#FFB23D', '#3DDC97', '#FF5A78', '#B9A6FF'];
  const AV = ['spark', 'wave', 'orbit', 'bolt', 'moon', 'flame', 'prism'];
  const st = prof ? { ...prof } : { name: '', color: COLORS[S.profiles.length % 7], avatar: AV[S.profiles.length % 7], kids: false };
  const m = modal(`<h2>${prof ? 'Edit profile' : 'New profile'}</h2>
    <div style="display:flex;justify-content:center;margin-bottom:22px"><div class="pv" style="width:110px;height:110px;border-radius:24px;display:grid;place-items:center;transition:all .4s"></div></div>
    <div class="field"><label>Name</label><input class="input" data-name value="${esc(st.name)}" maxlength="20" placeholder="Name"></div>
    <div class="field"><label>Avatar</label><div class="swatches" data-avs>${AV.map(a => `<button class="swatch" data-av="${a}" style="background:rgba(255,255,255,.06)"><svg><use href="#av-${a}"/></svg></button>`).join('')}</div></div>
    <div class="field"><label>Colour</label><div class="swatches">${COLORS.map(c => `<button class="swatch" data-col="${c}" style="background:${c};--sc:${c}"></button>`).join('')}</div></div>
    <div class="set-row" style="border:0;padding:6px 0"><div class="lbl"><b>Kids profile</b><span>Hides titles rated R / TV-MA</span></div><button class="toggle" data-kids></button></div>
    <div class="modal-actions">${prof && S.profiles.length > 1 ? `<button class="btn btn-ghost btn-sm" data-x="del" style="margin-right:auto;color:#ff8a8a">${icon('trash')} Delete</button>` : ''}<button class="btn btn-ghost btn-sm" data-close>Cancel</button><button class="btn btn-neon btn-sm" data-x="save">Save</button></div>`);
  const sync = () => {
    $('.pv', m).style.background = `linear-gradient(145deg, ${st.color}, ${st.color}55)`;
    $('.pv', m).style.boxShadow = `0 0 40px ${st.color}88`;
    $('.pv', m).innerHTML = `<svg style="font-size:60px"><use href="#av-${st.avatar}"/></svg>`;
    $$('[data-av]', m).forEach(b => b.classList.toggle('on', b.dataset.av === st.avatar));
    $$('[data-col]', m).forEach(b => b.classList.toggle('on', b.dataset.col === st.color));
    $('[data-kids]', m).classList.toggle('on', !!st.kids);
  };
  sync();
  m.addEventListener('click', async (e) => {
    const av = e.target.closest('[data-av]'); if (av) { st.avatar = av.dataset.av; sync(); }
    const c = e.target.closest('[data-col]'); if (c) { st.color = c.dataset.col; sync(); }
    if (e.target.closest('[data-kids]')) { st.kids = !st.kids; sync(); }
    const x = e.target.closest('[data-x]');
    if (!x) return;
    st.name = $('[data-name]', m).value.trim() || 'Viewer';
    if (x.dataset.x === 'save') {
      if (prof) { await window.ag.profiles.update(prof.id, { name: st.name, color: st.color, avatar: st.avatar, kids: st.kids }); Object.assign(prof, st); }
      else S.profiles.push(await window.ag.profiles.create(st));
    } else if (x.dataset.x === 'del') {
      await window.ag.profiles.remove(prof.id);
      S.profiles = S.profiles.filter(p => p.id !== prof.id);
    }
    closeModal();
    after && after();
  });
}
A.editProfile = editProfile;

// ---------------- onboarding ----------------
function onboarding() {
  $('#topbar').classList.add('hidden');
  const st = { step: 0, root: S.settings.root, folders: S.settings.folders, key: S.settings.tmdbKey || '', name: '' };
  const page = el('<div class="onb"></div>');
  const steps = (n) => `<div class="onb-steps">${[0, 1, 2, 3].map(i => `<i class="${i <= n ? 'on' : ''}"></i>`).join('')}</div>`;
  const draw = () => {
    let html = '';
    if (st.step === 0) html = `<div class="onb-card"><div style="margin-bottom:30px"><span class="glow-word" style="font-size:clamp(40px,6vw,80px)">afterglow<i>.</i></span></div><h1>Your movies, shows & music.<br><span style="background:var(--neon);-webkit-background-clip:text;color:transparent">Lit up.</span></h1><p class="lead">Afterglow turns your media disk into a cinematic home theatre — artwork, trailers, resume, subtitles, a music player with a live visualizer, and stats.</p><button class="btn btn-neon" data-next>${icon('play')} Get started</button></div>`;
    if (st.step === 1) {
      const F = st.folders;
      const r = (k, label, ic) => `<div class="fm-row"><div class="ic">${icon(ic)}</div><div class="info"><b>${label}</b>${F[k].length ? F[k].map(f => `<span>${esc(f)}</span>`).join('') : '<span class="none">Not found — add it manually</span>'}</div><button class="btn btn-ghost btn-sm" data-add="${k}">${icon('plus')}</button></div>`;
      html = `<div class="onb-card">${steps(0)}<h1>Connect your disk</h1><p class="lead">Choose the external disk (or the folder that holds your Movies, TV Shows and Music folders). Afterglow detects them by name — you can adjust below.</p>
        <button class="btn btn-neon" data-root style="margin-bottom:26px">${icon('disk')} ${st.root ? 'Change disk' : 'Choose disk'}</button>
        ${st.root ? `<div class="folder-map">${r('movies', 'Movies', 'film')}${r('tv', 'TV Shows', 'tv')}${r('music', 'Music & Music Videos', 'music')}</div>
        <button class="btn btn-primary" data-next ${F.movies.length + F.tv.length + F.music.length ? '' : 'disabled style="opacity:.4"'}>Continue ${icon('chev-r')}</button>` : ''}</div>`;
    }
    if (st.step === 2) html = `<div class="onb-card">${steps(1)}<h1>Posters, trailers & more</h1><p class="lead">Paste a free TMDB API key to pull artwork, logos, cast, episode names and trailers. You can skip this and add it later.</p>
      <div style="display:flex;gap:10px;max-width:560px;margin:0 auto"><input class="input" data-key type="password" value="${esc(st.key)}" placeholder="TMDB API key or read access token" style="font-family:var(--mono)"><button class="btn btn-neon btn-sm" data-test style="height:50px">Connect</button></div>
      <p class="help">Get one at <a data-ext="https://www.themoviedb.org/settings/api">themoviedb.org/settings/api</a> (free account → API → Developer).</p>
      <div style="margin-top:34px;display:flex;gap:12px;justify-content:center"><button class="btn btn-ghost" data-next>Skip for now</button></div></div>`;
    if (st.step === 3) html = `<div class="onb-card">${steps(2)}<h1>Who's watching?</h1><p class="lead">Create your profile. Add more later for family or friends — each gets their own Continue Watching, My List and stats.</p>
      <div style="max-width:420px;margin:0 auto"><input class="input" data-name placeholder="Your name" value="${esc(st.name)}" maxlength="20" style="text-align:center;font-size:20px"></div><br><button class="btn btn-neon" data-make>${icon('check')} Create profile</button></div>`;
    if (st.step === 4) html = `<div class="onb-card">${steps(3)}<div class="scan-orb"><i></i><i></i><i></i><b>0</b></div><h1>Scanning your library</h1><p class="lead scan-phase">Hang tight — this only takes long the first time.</p></div>`;
    page.innerHTML = html;
  };
  page.addEventListener('click', async (e) => {
    const t = e.target;
    if (t.closest('[data-next]')) { st.step++; draw(); }
    if (t.closest('[data-root]')) {
      const root = await window.ag.pickFolder('Choose your media disk');
      if (root) { st.root = root; st.folders = await window.ag.library.detect(root); draw(); }
    }
    const add = t.closest('[data-add]');
    if (add) { const p = await window.ag.pickFolder('Choose folder'); if (p) { st.folders[add.dataset.add] = [...new Set([...st.folders[add.dataset.add], p])]; draw(); } }
    const ext = t.closest('[data-ext]');
    if (ext) window.ag.openExternal(ext.dataset.ext);
    if (t.closest('[data-test]')) {
      st.key = $('[data-key]', page).value.trim();
      const r = await window.ag.tmdb.test(st.key);
      if (r.ok) { toast('TMDB connected', 'check'); st.step++; draw(); } else toast('Key didn\'t work: ' + r.error, 'x');
    }
    if (t.closest('[data-make]')) {
      st.name = $('[data-name]', page).value.trim() || 'Me';
      const prof = await window.ag.profiles.create({ name: st.name });
      S.profiles.push(prof);
      S.settings = await window.ag.settings.set({ root: st.root, folders: st.folders, tmdbKey: st.key, onboarded: true });
      st.step = 4; draw();
      const r = await window.ag.library.scan();
      if (r && r.error) toast(r.error, 'x');
      S.library = await window.ag.library.get();
      rebuild();
      await enterProfile(prof, null);
    }
  });
  page.addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.matches('[data-name]')) $('[data-make]', page).click(); });
  draw();
  $('#view').replaceChildren(page);
}

// ---------------- search ----------------
let searchKeysOff = null;
function openSearch() {
  if (!S.profile) return;
  const s = $('#search');
  if (!s.classList.contains('hidden')) { $('input', s).focus(); return; }
  s.classList.remove('hidden');
  s.innerHTML = `<div class="s-box"><div class="s-input">${icon('search')}<input placeholder="Movies, shows, actors, songs…" spellcheck="false"></div><div class="s-line"></div><button class="icon-btn s-close" data-sclose>${icon('x')}</button></div><div class="s-results"></div>`;
  const input = $('input', s);
  input.focus();
  const run = debounce(() => searchRender(input.value), 110);
  input.addEventListener('input', run);
  s.addEventListener('click', (e) => { if (e.target.closest('[data-sclose]')) closeSearch(); });
  searchRender('');
  searchKeysOff = pushKeys((e) => { if (e.key === 'Escape' && !$('#search').classList.contains('hidden')) { closeSearch(); return true; } return false; });
}
function closeSearch() {
  const s = $('#search');
  s.classList.add('hidden');
  s.innerHTML = '';
  searchKeysOff && searchKeysOff();
}
function searchRender(qRaw) {
  const box = $('#search .s-results');
  if (!box) return;
  const q = qRaw.trim().toLowerCase();
  if (!q) {
    box.innerHTML = `<div class="s-hint">Type to search across your whole library — titles, actors, genres, artists and songs.<br><br><kbd>Ctrl</kbd>+<kbd>K</kbd> or <kbd>/</kbd> opens search anywhere · <kbd>Esc</kbd> closes</div>`;
    return;
  }
  const score = (str) => { if (!str) return 0; const s = str.toLowerCase(); return s === q ? 100 : s.startsWith(q) ? 60 : s.includes(' ' + q) ? 40 : s.includes(q) ? 20 : 0; };
  const vids = [...movies(), ...shows()].map(x => {
    const m = metaOf(x) || {};
    let sc = Math.max(score(titleOf(x)), score(x.title));
    if (!sc && m.cast && m.cast.some(c => score(c.name) >= 40)) sc = 15;
    if (!sc && m.genres && m.genres.some(g => score(g) >= 60)) sc = 10;
    if (!sc && (m.director && score(m.director) >= 40)) sc = 14;
    return [x, sc];
  }).filter(([, s]) => s).sort((a, b) => b[1] - a[1]).map(([x]) => x).slice(0, 30);
  const artists = S.artists.filter(a => score(a.title)).sort((a, b) => score(b.title) - score(a.title)).slice(0, 12);
  const albums = S.albums.filter(a => score(a.title) || score(a.artist) >= 60).slice(0, 18);
  const songs = S.library.tracks.filter(t => score(t.title)).sort((a, b) => score(b.title) - score(a.title)).slice(0, 12);
  const mvs = S.library.musicVideos.filter(v => score(v.title) || score(v.artist)).slice(0, 12);
  const eps = [];
  for (const sh of shows()) for (const e of sh.episodes) { const em = (metaOf(e) && metaOf(e).seasons && metaOf(e).seasons[e.season] && metaOf(e).seasons[e.season].episodes[e.episode]) || {}; if (score(em.name || e.fileTitle) >= 40) eps.push(e); if (eps.length > 11) break; }
  let html = '';
  if (vids.length) html += `<div class="section"><h2>Movies & Shows</h2></div><div class="grid">${vids.map(x => posterCard(x, { caption: true })).join('')}</div>`;
  if (eps.length) html += `<div class="section" style="margin-top:50px"><h2>Episodes</h2></div><div class="grid wide">${eps.map(e => wideCard(e, { play: true })).join('')}</div>`;
  if (artists.length) html += `<div class="section" style="margin-top:50px"><h2>Artists</h2></div><div class="grid square">${artists.map(artistCard).join('')}</div>`;
  if (albums.length) html += `<div class="section" style="margin-top:50px"><h2>Albums</h2></div><div class="grid square">${albums.map(albumCard).join('')}</div>`;
  if (songs.length) html += `<div class="section" style="margin-top:50px"><h2>Songs</h2></div><div class="tracks s-songs">${songs.map((t, i) => trackRow(t, i)).join('')}</div>`;
  if (mvs.length) html += `<div class="section" style="margin-top:50px"><h2>Music Videos</h2></div><div class="grid wide">${mvs.map(v => wideCard(v)).join('')}</div>`;
  box.innerHTML = html || `<div class="s-hint">No matches for “${esc(qRaw)}”.</div>`;
  const sl = $('.s-songs', box); if (sl) sl._list = songs;
  enhance(box);
  box.addEventListener('click', (e) => { if (e.target.closest('.trk[data-track]')) closeSearch(); }, { once: true });
}

A.go = go; A.back = back; A.play = playItem; A.open = openItem;
boot();

// top-bar clock
const tickClock = () => { const c = document.getElementById('clock'); if (c) c.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', hour12: false }); };
tickClock(); setInterval(tickClock, 15000);
