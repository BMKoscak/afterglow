// Page views: home, movies, shows, music, my list, detail, album/artist/playlist, stats, settings.
import {
  S, emit, byId, metaOf, epMeta, titleOf, yearOf, posterUrl, backdropUrl, logoUrl, stillUrl, genresOf, movies, shows, allowed,
  continueWatching, recentlyAdded, inMyList, toggleMyList, progFrac, isWatched, showResume, epCode, epTitle, prog, saveProgress, isEpisode, showOf, albumIdOf
} from './state.js';
import { $, $$, esc, icon, el, fmtRuntime, fmtBytes, fmtTime, toast, countUp, debounce, shuffle, wireImages } from './util.js';
import { A, posterCard, wideCard, albumCard, artistCard, playlistCard, cardFor, row, enhance, trackRow } from './components.js';
import { currentTrack, isMusicPlaying } from './music.js';
import { applySubStyle } from './player.js';

// ============ HOME ============
export function home() {
  const page = el('<div class="page"></div>');
  const lib = S.library;
  const total = lib.movies.length + lib.shows.length + lib.tracks.length + lib.musicVideos.length;
  if (!total) {
    page.innerHTML = `<div class="hero-empty"><div class="empty"><div class="big">${icon('disk')}</div><h3>Your library is empty</h3><p>Point Afterglow at your media disk to get started.</p><br><button class="btn btn-neon" data-go="settings">${icon('folder')} Set up library</button></div></div>`;
    return { page };
  }
  const cw = continueWatching();
  const featured = pickFeatured(cw);
  let html = featured.length ? heroHtml(featured) : '<div style="height:40px"></div>';
  html += `<div class="rows"${featured.length ? '' : ' style="margin-top:0"'}>`;
  html += row('Continue Watching', cw.map(c => wideCard(c.item, { play: true, upNext: c.upNext })).join(''));
  const my = S.user.myList.map(byId).filter(x => x && allowed(x));
  html += row('My List', my.map(x => posterCard(x)).join(''), { more: 'mylist' });
  html += row('Recently Added Movies', recentlyAdded(movies()).map(x => posterCard(x)).join(''), { more: 'movies' });
  html += row('Recently Updated Shows', recentlyAdded(shows()).map(x => posterCard(x)).join(''), { more: 'shows' });
  const top = [...movies(), ...shows()].filter(x => (metaOf(x) || {}).rating >= 7.4).sort((a, b) => metaOf(b).rating - metaOf(a).rating).slice(0, 20);
  html += row('Critically Acclaimed', top.map(x => posterCard(x)).join(''));
  // genre rows
  const gc = {};
  for (const x of [...movies(), ...shows()]) for (const g of genresOf(x)) gc[g] = (gc[g] || 0) + 1;
  const topGenres = Object.entries(gc).filter(([, n]) => n >= 3).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([g]) => g);
  for (const g of topGenres) html += row(g, shuffle([...movies(), ...shows()].filter(x => genresOf(x).includes(g))).slice(0, 24).map(x => posterCard(x)).join(''));
  const recentAlbums = [...new Set(S.user.recentMusic.map(id => byId(id)).filter(Boolean).map(t => S.index.get(albumIdOf(t))))].filter(Boolean).slice(0, 20);
  html += row('Jump Back Into Music', recentAlbums.map(albumCard).join(''), { more: 'music' });
  html += row('New Music', recentlyAdded(S.albums).map(albumCard).join(''), { more: 'music' });
  html += row('Music Videos', recentlyAdded(lib.musicVideos, 24).map(v => wideCard(v)).join(''));
  html += row('Unwatched Movies', shuffle(movies().filter(m => !isWatched(m.id))).slice(0, 24).map(x => posterCard(x)).join(''), { more: 'movies' });
  html += '</div>';
  page.innerHTML = html;
  enhance(page);
  const cleanup = featured.length ? startHero(page, featured) : null;
  return { page, cleanup };
}

function pickFeatured(cw) {
  const pool = [...movies(), ...shows()].filter(x => backdropUrl(x));
  const fromCw = cw.map(c => (isEpisode(c.item) ? showOf(c.item) : c.item)).filter(x => backdropUrl(x));
  const recent = recentlyAdded(pool, 6);
  const rated = shuffle(pool.filter(x => (metaOf(x) || {}).rating >= 7)).slice(0, 4);
  const out = [];
  for (const x of [...fromCw.slice(0, 1), ...recent.slice(0, 2), ...rated, ...shuffle(pool)]) if (!out.includes(x) && out.length < 6) out.push(x);
  return out;
}

function heroHtml(items) {
  return `<section class="hero">${items.map((it, i) => {
    const m = metaOf(it) || {};
    const logo = logoUrl(it);
    const isShow = it.type === 'show';
    const resume = isShow ? showResume(it) : null;
    const p = isShow ? prog(resume.id) : prog(it.id);
    const resuming = p && !p.watched && p.pos > 30;
    return `<div class="hero-slide ${i === 0 ? 'on' : ''}" data-i="${i}" data-id="${it.id}">
      <div class="hero-art"><div class="hero-bg" style="background-image:url('${backdropUrl(it, 'original')}')"></div><div class="hero-trailer"></div></div>
      <div class="hero-shade"></div>
      <div class="hero-content">
        <div class="hero-kicker reveal">${isShow ? 'Series' : 'Film'}${m.genres && m.genres[0] ? ' · ' + esc(m.genres[0]) : ''}</div>
        ${logo ? `<img class="hero-logo reveal" src="${logo}" alt="${esc(titleOf(it))}">` : `<h1 class="hero-title reveal">${esc(titleOf(it))}</h1>`}
        <div class="hero-meta reveal">${m.rating ? `<span class="rating">${icon('star')} ${m.rating.toFixed(1)}</span>` : ''}<span>${esc(yearOf(it))}</span>${m.certification ? `<span class="pill">${esc(m.certification)}</span>` : ''}${isShow ? `<span>${it.seasons.length} Season${it.seasons.length > 1 ? 's' : ''}</span>` : m.runtime ? `<span>${fmtRuntime(m.runtime)}</span>` : ''}</div>
        <p class="hero-overview reveal">${esc(m.overview || '')}</p>
        <div class="hero-actions reveal">
          <button class="btn btn-primary" data-play="${it.id}" data-nav>${icon('play')} ${resuming ? 'Resume' : 'Play'}${isShow && resume ? ` <small style="opacity:.6;font-weight:500">${epCode(resume)}</small>` : ''}</button>
          <button class="btn btn-glass" data-open="${it.id}" data-nav>${icon('info')} More Info</button>
          <button class="btn btn-round ${inMyList(it.id) ? 'on' : ''}" data-mylist="${it.id}" title="My List" data-nav>${icon(inMyList(it.id) ? 'check' : 'plus')}</button>
        </div>
      </div></div>`;
  }).join('')}
  ${items.length > 1 ? `<div class="hero-dots">${items.map((_, i) => `<button class="${i === 0 ? 'on' : ''}" data-dot="${i}" tabindex="-1"><i></i></button>`).join('')}</div>` : ''}
  <button class="btn btn-round hero-mute hidden" data-hero-mute title="Unmute trailer">${icon('mute')}</button>
  </section>`;
}

function startHero(page, items) {
  const hero = $('.hero', page);
  const MS = 12000;
  hero.style.setProperty('--hero-ms', MS + 'ms');
  let cur = 0, timer = null, trailerT = null, playingTrailer = false, muted = true;
  const slides = $$('.hero-slide', hero), dots = $$('.hero-dots button', hero);
  const muteBtn = $('[data-hero-mute]', hero);
  const ytWin = () => { const f = $('.hero-slide.on iframe', hero); return f && f.contentWindow; };
  const cmd = (func, args = []) => { const w = ytWin(); if (w) w.postMessage(JSON.stringify({ event: 'command', func, args }), '*'); };

  const stopTrailer = () => {
    clearTimeout(trailerT);
    playingTrailer = false;
    muteBtn.classList.add('hidden');
    $$('.hero-trailer', hero).forEach(t => { t.classList.remove('on'); setTimeout(() => { if (!t.classList.contains('on')) t.innerHTML = ''; }, 1500); });
  };
  const show = (i) => {
    stopTrailer();
    slides[cur].classList.remove('on'); dots[cur]?.classList.remove('on');
    cur = (i + slides.length) % slides.length;
    slides[cur].classList.add('on');
    const d = dots[cur];
    if (d) { d.classList.remove('on'); void d.offsetWidth; d.classList.add('on'); }
    schedule();
  };
  const schedule = () => {
    clearTimeout(timer);
    if (slides.length > 1) timer = setTimeout(() => { if (!playingTrailer) show(cur + 1); }, MS);
    const it = byId(slides[cur].dataset.id);
    const m = metaOf(it);
    if (S.settings.heroTrailers && m && m.trailer) trailerT = setTimeout(() => loadTrailer(m.trailer), 4500);
  };
  const loadTrailer = (key) => {
    if (isMusicPlaying() || !document.hasFocus() || !$('#player').classList.contains('hidden')) return;
    const box = $('.hero-trailer', slides[cur]);
    const params = new URLSearchParams({ autoplay: 1, mute: 1, controls: 0, loop: 0, modestbranding: 1, rel: 0, iv_load_policy: 3, playsinline: 1, enablejsapi: 1, disablekb: 1, fs: 0, origin: location.origin });
    box.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${key}?${params}" allow="autoplay; encrypted-media" referrerpolicy="strict-origin-when-cross-origin"></iframe>`;
    const f = $('iframe', box);
    f.addEventListener('load', () => { f.contentWindow.postMessage(JSON.stringify({ event: 'listening', id: 1, channel: 'widget' }), '*'); });
  };
  const onMsg = (e) => {
    if (!/youtube/.test(e.origin)) return;
    let d; try { d = JSON.parse(e.data); } catch { return; }
    const state = d.event === 'onStateChange' ? d.info : d.event === 'infoDelivery' && d.info ? d.info.playerState : undefined;
    const box = $('.hero-slide.on .hero-trailer', hero);
    if (!box) return;
    if (state === 1 && !box.classList.contains('on')) {
      box.classList.add('on'); playingTrailer = true; clearTimeout(timer);
      muteBtn.classList.remove('hidden');
      muted = true; $('use', muteBtn).setAttribute('href', '#i-mute');
      dots[cur]?.classList.remove('on');
    }
    if (state === 0) { stopTrailer(); timer = setTimeout(() => show(cur + 1), 1500); }
  };
  window.addEventListener('message', onMsg);
  hero.addEventListener('click', (e) => {
    const d = e.target.closest('[data-dot]');
    if (d) show(+d.dataset.dot);
    if (e.target.closest('[data-hero-mute]')) { muted = !muted; cmd(muted ? 'mute' : 'unMute'); if (!muted) cmd('setVolume', [70]); $('use', muteBtn).setAttribute('href', muted ? '#i-mute' : '#i-vol'); }
  });
  const onBlur = () => { cmd('pauseVideo'); };
  const onFocus = () => { if (playingTrailer) cmd('playVideo'); };
  window.addEventListener('blur', onBlur);
  window.addEventListener('focus', onFocus);
  dots[0]?.classList.add('on');
  schedule();
  // parallax on scroll
  const view = $('#view');
  const onScroll = () => { const y = view.scrollTop; $$('.hero-bg', hero).forEach(b => { b.style.translate = `0 ${y * 0.35}px`; }); const fade = Math.max(0, 1 - y / 500); const c = $('.hero-slide.on .hero-content', hero); if (c) c.style.opacity = fade; const dd = $('.hero-dots', hero); if (dd) dd.style.opacity = fade; if (y > 400 && playingTrailer) cmd('pauseVideo'); };
  view.addEventListener('scroll', onScroll, { passive: true });
  return () => { clearTimeout(timer); clearTimeout(trailerT); window.removeEventListener('message', onMsg); window.removeEventListener('blur', onBlur); window.removeEventListener('focus', onFocus); view.removeEventListener('scroll', onScroll); hero.querySelectorAll('iframe').forEach(f => f.remove()); };
}

// ============ MOVIES / SHOWS GRID ============
export function catalog(kind) {
  const page = el('<div class="page"></div>');
  const all = kind === 'movies' ? movies() : shows();
  const genres = [...new Set(all.flatMap(genresOf))].sort();
  const st = catalog.state[kind] || (catalog.state[kind] = { genre: null, sort: 'added', filter: 'all' });
  page.innerHTML = `
    <div class="page-head"><div><h1 class="page-title">${kind === 'movies' ? 'Movies' : 'TV <span class="accent">Shows</span>'}</h1><div class="page-sub">${all.length} title${all.length === 1 ? '' : 's'} in your collection</div></div></div>
    <div class="toolbar">
      <div class="chips"><button class="chip ${!st.genre ? 'on' : ''}" data-genre="">All</button>${genres.map(g => `<button class="chip ${st.genre === g ? 'on' : ''}" data-genre="${esc(g)}">${esc(g)}</button>`).join('')}</div>
      <div class="select"><select data-filter>${[['all', 'All'], ['unwatched', 'Unwatched'], ['progress', 'In progress'], ['watched', 'Watched']].map(([v, l]) => `<option value="${v}" ${st.filter === v ? 'selected' : ''}>${l}</option>`).join('')}</select>${icon('chev-d')}</div>
      <div class="select"><select data-sort>${[['added', 'Recently added'], ['title', 'A–Z'], ['year', 'Newest'], ['rating', 'Top rated']].map(([v, l]) => `<option value="${v}" ${st.sort === v ? 'selected' : ''}>${l}</option>`).join('')}</select>${icon('chev-d')}</div>
    </div>
    <div class="grid-host"></div>`;
  const render = () => {
    let list = all.filter(x => !st.genre || genresOf(x).includes(st.genre));
    const w = (x) => (x.type === 'show' ? x.episodes.every(e => isWatched(e.id)) : isWatched(x.id));
    const ip = (x) => (x.type === 'show' ? x.episodes.some(e => progFrac(e.id) > 0.02) && !w(x) : progFrac(x.id) > 0.02 && !w(x));
    if (st.filter === 'unwatched') list = list.filter(x => !w(x));
    if (st.filter === 'watched') list = list.filter(w);
    if (st.filter === 'progress') list = list.filter(ip);
    const sorts = {
      added: (a, b) => (b.added || 0) - (a.added || 0),
      title: (a, b) => titleOf(a).localeCompare(titleOf(b)),
      year: (a, b) => (+yearOf(b) || 0) - (+yearOf(a) || 0),
      rating: (a, b) => ((metaOf(b) || {}).rating || 0) - ((metaOf(a) || {}).rating || 0)
    };
    list.sort(sorts[st.sort]);
    const host = $('.grid-host', page);
    host.innerHTML = list.length ? `<div class="grid">${list.map(x => posterCard(x, { caption: true })).join('')}</div>` : `<div class="empty"><div class="big">${icon(kind === 'movies' ? 'film' : 'tv')}</div><h3>Nothing here</h3><p>Try another filter.</p></div>`;
    enhance(host);
  };
  page.addEventListener('click', (e) => {
    const c = e.target.closest('[data-genre]');
    if (c) { st.genre = c.dataset.genre || null; $$('.chip', page).forEach(x => x.classList.toggle('on', x === c)); render(); }
  });
  page.addEventListener('change', (e) => {
    if (e.target.matches('[data-sort]')) { st.sort = e.target.value; render(); }
    if (e.target.matches('[data-filter]')) { st.filter = e.target.value; render(); }
  });
  render();
  return { page };
}
catalog.state = {};

// ============ MY LIST ============
export function mylist() {
  const page = el('<div class="page"></div>');
  const items = S.user.myList.map(byId).filter(x => x && allowed(x));
  page.innerHTML = `<div class="page-head"><div><h1 class="page-title">My <span class="accent">List</span></h1><div class="page-sub">Saved for later</div></div></div>
    ${items.length ? `<div class="grid">${items.map(x => posterCard(x, { caption: true })).join('')}</div>` : `<div class="empty"><div class="big">${icon('plus')}</div><h3>Your list is empty</h3><p>Hit the + on any movie or show to save it here.</p></div>`}`;
  enhance(page);
  return { page };
}

// ============ DETAIL (movie / show) ============
export function detail({ id, season }) {
  const it = byId(id);
  const page = el('<div class="page detail"></div>');
  if (!it) { page.innerHTML = '<div class="empty"><h3>Not found</h3></div>'; return { page }; }
  const m = metaOf(it) || {};
  const isShow = it.type === 'show';
  const logo = logoUrl(it);
  const resumeEp = isShow ? showResume(it) : null;
  const p = prog(isShow ? resumeEp.id : it.id);
  const resuming = p && !p.watched && p.pos > 30;
  const bd = backdropUrl(it, 'original');
  const poster = posterUrl(it, 'w500');
  const curSeason = season ?? (resumeEp ? resumeEp.season : it.seasons ? it.seasons[0] : null);
  page.innerHTML = `
    <button class="back-btn" data-back title="Back">${icon('back')}</button>
    <section class="detail-hero">
      <div class="hero-art"><div class="hero-bg" style="background-image:url('${bd || ''}');${bd ? '' : 'background:var(--ph-d,#1B2326)'}"></div></div>
      <div class="hero-shade"></div>
      <div class="detail-content">
        <div class="detail-poster">${poster ? `<img src="${poster}">` : `<div class="ph" style="--ph:linear-gradient(160deg,#ff2e88aa,#1b0b3a)"><b>${esc(titleOf(it))}</b></div>`}</div>
        <div class="detail-info">
          ${logo ? `<img class="hero-logo" src="${logo}" style="max-height:140px">` : `<h1 class="hero-title">${esc(titleOf(it))}</h1>`}
          ${m.tagline ? `<div class="tagline">“${esc(m.tagline)}”</div>` : ''}
          <div class="hero-meta">${m.rating ? `<span class="rating">${icon('star')} ${m.rating.toFixed(1)}</span>` : ''}<span>${esc(yearOf(it))}${isShow && m.lastYear && m.lastYear !== m.year ? '–' + m.lastYear : ''}</span>${m.certification ? `<span class="pill">${esc(m.certification)}</span>` : ''}${isShow ? `<span>${it.seasons.length} Season${it.seasons.length > 1 ? 's' : ''} · ${it.episodes.length} Episodes</span>` : m.runtime ? `<span>${fmtRuntime(m.runtime)}</span>` : ''}${m.status && isShow ? `<span class="pill">${esc(m.status)}</span>` : ''}</div>
          ${m.genres && m.genres.length ? `<div class="genres">${m.genres.map(g => `<span>${esc(g)}</span>`).join('')}</div>` : ''}
          <p class="hero-overview" style="-webkit-line-clamp:4">${esc(m.overview || (m.title ? '' : 'No metadata yet — add a TMDB key in Settings or use “Fix match”.'))}</p>
          <div class="hero-actions">
            <button class="btn btn-primary" data-play="${it.id}" data-nav>${icon('play')} ${resuming ? 'Resume' : 'Play'}${isShow ? ` ${epCode(resumeEp)}` : ''}</button>
            ${resuming ? `<button class="btn btn-glass" data-restart="${isShow ? resumeEp.id : it.id}" data-nav>${icon('refresh')} From start</button>` : ''}
            ${m.trailer ? `<button class="btn btn-glass" data-trailer="${m.trailer}" data-nav>${icon('film')} Trailer</button>` : ''}
            <button class="btn btn-round ${inMyList(it.id) ? 'on' : ''}" data-mylist="${it.id}" title="My List" data-nav>${icon(inMyList(it.id) ? 'check' : 'plus')}</button>
            ${!isShow ? `<button class="btn btn-round ${isWatched(it.id) ? 'on' : ''}" data-togglewatched="${it.id}" title="Mark watched" data-nav>${icon('check')}</button>` : ''}
          </div>
          ${resuming ? `<div style="margin-top:16px;display:flex;align-items:center;gap:12px;font-size:13px;color:var(--muted)"><div style="width:220px;height:4px;border-radius:4px;background:rgba(255,255,255,.15);overflow:hidden"><div style="height:100%;width:${p.pos / p.dur * 100}%;background:var(--neon);box-shadow:var(--glow)"></div></div>${fmtTime(p.dur - p.pos)} left</div>` : ''}
        </div>
      </div>
    </section>
    <div class="tabs">${isShow ? '<button class="tab on" data-tab="episodes">Episodes</button>' : ''}<button class="tab ${isShow ? '' : 'on'}" data-tab="about">About</button><button class="tab" data-tab="tech">File info</button></div>
    <div class="tab-body"></div>`;

  const body = $('.tab-body', page);
  const renderTab = (tab) => {
    $$('.tab', page).forEach(t => t.classList.toggle('on', t.dataset.tab === tab));
    body.innerHTML = '';
    body.style.animation = 'none'; void body.offsetWidth; body.style.animation = 'rise .6s var(--ease) both';
    if (tab === 'episodes') {
      const s = page.dataset.season != null ? +page.dataset.season : curSeason;
      const eps = it.episodes.filter(e => e.season === s);
      const sm = m.seasons && m.seasons[s];
      body.innerHTML = `<div class="section"><div class="season-bar">${it.seasons.map(n => `<button class="chip ${n === s ? 'on' : ''}" data-season="${n}">${n === 0 ? 'Specials' : 'Season ' + n}</button>`).join('')}</div>
        ${sm && sm.overview ? `<p style="color:var(--muted);max-width:900px;margin-bottom:20px;line-height:1.55">${esc(sm.overview)}</p>` : ''}
        <div class="episodes">${eps.map(e => {
          const em = epMeta(e) || {};
          const f = progFrac(e.id);
          const still = stillUrl(e);
          return `<div class="ep" data-play="${e.id}" tabindex="-1">
            <div class="ep-num">${e.episode}</div>
            <div class="ep-still">${still ? `<img loading="lazy" src="${still}">` : `<div class="ph" style="--ph:linear-gradient(135deg,#2a1440,#0d0a18)"></div>`}<div class="play-o"><span>${icon('play')}</span></div>${f > 0.02 ? `<div class="prog"><i style="width:${f * 100}%"></i></div>` : ''}</div>
            <div class="ep-body"><h4>${esc(epTitle(e))} ${isWatched(e.id) ? icon('check', 'ep-check') : ''}<small>${em.runtime ? em.runtime + 'm' : ''}${em.airDate ? ' · ' + em.airDate : ''}</small></h4><p>${esc(em.overview || '')}</p></div>
          </div>`;
        }).join('')}</div></div>`;
    } else if (tab === 'about') {
      body.innerHTML = `${m.cast && m.cast.length ? `<div class="section"><h2>Cast</h2><div class="cast">${m.cast.map(c => `<div class="cast-p"><div class="ph-img">${c.photo ? `<img loading="lazy" src="/tmdbimg/w185${c.photo}">` : ''}</div><b>${esc(c.name)}</b><span>${esc(c.character || '')}</span></div>`).join('')}</div></div>` : ''}
        <div class="section"><h2>Details</h2><div class="facts">
          ${m.director ? fact('Director', m.director) : ''}${m.creators && m.creators.length ? fact('Created by', m.creators.join(', ')) : ''}
          ${m.networks && m.networks.length ? fact('Network', m.networks.join(', ')) : ''}${m.releaseDate ? fact('Released', m.releaseDate) : ''}
          ${m.collection ? fact('Collection', m.collection) : ''}${m.votes ? fact('TMDB votes', m.votes.toLocaleString()) : ''}
          ${m.originalTitle && m.originalTitle !== m.title ? fact('Original title', m.originalTitle) : ''}
        </div></div>
        <div class="section"><button class="btn btn-ghost btn-sm" data-fixmatch="${it.id}">${icon('edit')} Fix match</button> <button class="btn btn-ghost btn-sm" data-reveal="${isShow ? it.episodes[0].id : it.id}">${icon('folder-open')} Show in folder</button></div>`;
    } else if (tab === 'tech') {
      const target = isShow ? resumeEp : it;
      body.innerHTML = `<div class="section"><h2>${isShow ? esc(epCode(target)) + ' · ' : ''}Technical</h2><div class="facts">${fact('File', target.file)}${fact('Size', fmtBytes(target.size))}${fact('Subtitles on disk', (target.subs || []).map(s => s.label).join(', ') || 'None')}</div><div class="facts tech-live" style="margin-top:18px"><div class="fact"><small>Analysing</small><span>…</span></div></div></div>`;
      window.ag.plan(target.id, S.caps).then(pl => {
        const box = $('.tech-live', body);
        if (!box) return;
        if (pl.error) { box.innerHTML = fact('Status', pl.error === 'offline' ? 'Disk not connected' : pl.error); return; }
        box.innerHTML = fact('Playback', pl.mode === 'direct' ? 'Direct play' : pl.video && pl.video.transcode ? 'Transcode (CPU)' : 'Remux (no quality loss)') +
          (pl.video ? fact('Video', `${pl.video.codec.toUpperCase()} · ${pl.video.width}×${pl.video.height}${pl.video.hdr ? ' · HDR' : ''}`) : '') +
          fact('Duration', fmtTime(pl.duration)) +
          fact('Audio tracks', pl.audio.map(a => `${(a.lang || 'und').toUpperCase()} ${a.codec}${a.channels ? ' ' + a.channels + 'ch' : ''}`).join(', ') || '—') +
          fact('Embedded subtitles', pl.subs.map(s => `${(s.lang || 'und').toUpperCase()}${s.text ? '' : ' (image)'}`).join(', ') || 'None');
      });
    }
    wireImages(body);
  };
  page.addEventListener('click', (e) => {
    const t = e.target.closest('[data-tab]');
    if (t) renderTab(t.dataset.tab);
    const s = e.target.closest('[data-season]');
    if (s) { page.dataset.season = s.dataset.season; renderTab('episodes'); }
  });
  renderTab(isShow ? 'episodes' : 'about');
  return { page, noTop: false };
}

const fact = (k, v) => `<div class="fact"><small>${esc(k)}</small><span>${esc(v)}</span></div>`;

// ============ MUSIC ============
export function music({ tab } = {}) {
  const page = el('<div class="page"></div>');
  tab = tab || music.tab || 'overview';
  music.tab = tab;
  const tabs = [['overview', 'Overview'], ['albums', 'Albums'], ['artists', 'Artists'], ['songs', 'Songs'], ['videos', 'Music Videos'], ['playlists', 'Playlists'], ['liked', 'Liked']];
  page.innerHTML = `<div class="page-head"><div><h1 class="page-title"><span class="accent">Music</span></h1><div class="page-sub">${S.library.tracks.length} songs · ${S.albums.length} albums · ${S.artists.length} artists</div></div>
    <div style="margin-left:auto;display:flex;gap:10px"><button class="btn btn-neon" data-shuffle-all ${S.library.tracks.length ? '' : 'disabled'}>${icon('shuffle')} Shuffle all</button></div></div>
    <div class="tabs" style="margin-top:0">${tabs.map(([k, l]) => `<button class="tab ${k === tab ? 'on' : ''}" data-mtab="${k}">${l}</button>`).join('')}</div>
    <div class="m-body"></div>`;
  const body = $('.m-body', page);
  const render = () => {
    const L = S.library;
    let html = '';
    if (!L.tracks.length && !L.musicVideos.length) html = `<div class="empty"><div class="big">${icon('music')}</div><h3>No music found</h3><p>Add your music folder in Settings → Library.</p></div>`;
    else if (tab === 'overview') {
      const recent = S.user.recentMusic.map(byId).filter(Boolean);
      const recentAlbums = [...new Set(recent.map(t => S.albums.find(a => a.tracks.includes(t))))].filter(Boolean);
      const most = Object.entries(S.user.plays).sort((a, b) => b[1] - a[1]).map(([id]) => byId(id)).filter(Boolean).slice(0, 10);
      html += row('Recently Played', recentAlbums.slice(0, 20).map(albumCard).join(''));
      if (most.length) html += `<section class="row"><div class="row-head"><h3 class="row-title">On Repeat</h3></div><div class="tracks">${most.map((t, i) => trackRow(t, i)).join('')}</div></section>`;
      html += row('Recently Added', recentlyAdded(S.albums, 24).map(albumCard).join(''));
      html += row('Artists', S.artists.slice().sort((a, b) => b.tracks.length - a.tracks.length).slice(0, 24).map(artistCard).join(''));
      html += row('Music Videos', recentlyAdded(L.musicVideos, 24).map(v => wideCard(v)).join(''));
      html += row('Your Playlists', S.user.playlists.map(p => playlistCard({ ...p, type: 'playlist' })).join(''));
    } else if (tab === 'albums') html = `<div class="grid square">${[...S.albums].sort((a, b) => a.artist.localeCompare(b.artist) || a.title.localeCompare(b.title)).map(albumCard).join('')}</div>`;
    else if (tab === 'artists') html = `<div class="grid square">${S.artists.map(artistCard).join('')}</div>`;
    else if (tab === 'songs') {
      const list = [...L.tracks].sort((a, b) => a.artist.localeCompare(b.artist) || (a.album || '').localeCompare(b.album || '') || (a.track || 0) - (b.track || 0));
      html = `<div class="tracks" data-list="songs"><div class="trk trk-head"><span class="n">#</span><span>Title</span><span>Album</span><span></span><span class="d">⏱</span></div>${list.map((t, i) => trackRow(t, i)).join('')}</div>`;
      body._list = list;
    } else if (tab === 'videos') html = L.musicVideos.length ? `<div class="grid wide">${[...L.musicVideos].sort((a, b) => a.artist.localeCompare(b.artist)).map(v => wideCard(v)).join('')}</div>` : `<div class="empty"><h3>No music videos</h3></div>`;
    else if (tab === 'playlists') html = `<div class="section" style="margin-top:0"><button class="btn btn-ghost" data-newpl>${icon('plus')} New playlist</button></div><div class="grid square">${S.user.playlists.map(p => playlistCard({ ...p, type: 'playlist' })).join('')}</div>`;
    else if (tab === 'liked') {
      const list = S.user.likes.map(byId).filter(Boolean);
      body._list = list;
      html = list.length ? `<div class="section" style="margin-top:0"><button class="btn btn-neon" data-playlist-play="liked">${icon('play')} Play liked songs</button></div><div class="tracks" data-list="liked">${list.map((t, i) => trackRow(t, i)).join('')}</div>` : `<div class="empty"><div class="big">${icon('heart')}</div><h3>No liked songs yet</h3><p>Tap the heart on any song.</p></div>`;
    }
    body.innerHTML = html;
    enhance(body);
    markPlaying(body);
  };
  page.addEventListener('click', (e) => {
    const t = e.target.closest('[data-mtab]');
    if (t) { tab = music.tab = t.dataset.mtab; $$('[data-mtab]', page).forEach(x => x.classList.toggle('on', x === t)); render(); }
  });
  render();
  return { page };
}

export function markPlaying(root) {
  const cur = currentTrack();
  $$('.trk[data-track]', root).forEach(r => {
    const on = cur && r.dataset.track === cur.id;
    r.classList.toggle('playing', !!on);
    const n = $('.n', r);
    if (!n) return;
    if (on) { if (!n.dataset.orig) n.dataset.orig = n.textContent; n.innerHTML = `<span class="eq ${isMusicPlaying() ? '' : 'paused'}"><i></i><i></i><i></i></span>`; }
    else if (n.dataset.orig) { n.textContent = n.dataset.orig; delete n.dataset.orig; }
  });
}

export function album({ id }) {
  const page = el('<div class="page album-page" style="padding-top:0"></div>');
  const a = byId(id);
  if (!a) { page.innerHTML = '<div class="empty">Not found</div>'; return { page }; }
  const total = a.tracks.reduce((s, t) => s + (t.duration || 0), 0);
  page.innerHTML = `<button class="back-btn" data-back>${icon('back')}</button>
    <div class="album-head"><div class="blurbg" style="background-image:url('${a.cover ? '/cover/' + a.cover : ''}')"></div>
      <div class="album-cover">${a.cover ? `<img src="/cover/${a.cover}">` : ''}</div>
      <div class="album-meta"><small>Album</small><h1>${esc(a.title)}</h1><p><b style="color:#fff">${esc(a.artist)}</b>${a.year ? ' · ' + a.year : ''} · ${a.tracks.length} songs · ${Math.round(total / 60)} min</p>
        <div class="album-actions"><button class="btn btn-neon" data-play="${a.id}" data-nav>${icon('play')} Play</button><button class="btn btn-glass" data-shuffle="${a.id}" data-nav>${icon('shuffle')} Shuffle</button><button class="btn btn-ghost" data-queue="${a.id}" data-nav>${icon('queue')} Add to queue</button><button class="btn btn-ghost" data-addpl="${a.id}" data-nav>${icon('plus')} Playlist</button></div></div>
    </div>
    <div class="tracks" data-list="album">${a.tracks.map((t, i) => trackRow(t, i, { num: t.track || i + 1, cover: false })).join('')}</div>`;
  page.querySelector('.tracks')._list = a.tracks;
  markPlaying(page);
  return { page };
}

export function artist({ id }) {
  const page = el('<div class="page album-page" style="padding-top:0"></div>');
  const r = byId(id);
  if (!r) { page.innerHTML = '<div class="empty">Not found</div>'; return { page }; }
  const albums = [...r.albums].map(byId).filter(Boolean);
  const top = [...r.tracks].sort((a, b) => (S.user.plays[b.id] || 0) - (S.user.plays[a.id] || 0)).slice(0, 10);
  page.innerHTML = `<button class="back-btn" data-back>${icon('back')}</button>
    <div class="album-head"><div class="blurbg" style="background-image:url('${r.cover ? '/cover/' + r.cover : ''}')"></div>
      <div class="album-cover" style="border-radius:50%">${r.cover ? `<img src="/cover/${r.cover}">` : ''}</div>
      <div class="album-meta"><small>Artist</small><h1>${esc(r.title)}</h1><p>${r.tracks.length} songs · ${albums.length} album${albums.length === 1 ? '' : 's'}${r.videos.length ? ` · ${r.videos.length} videos` : ''}</p>
        <div class="album-actions"><button class="btn btn-neon" data-play="${r.id}" data-nav>${icon('play')} Play</button><button class="btn btn-glass" data-shuffle="${r.id}" data-nav>${icon('shuffle')} Shuffle</button></div></div></div>
    <div class="section"><h2>Popular</h2></div><div class="tracks" data-list="artist">${top.map((t, i) => trackRow(t, i)).join('')}</div>
    <div style="margin-top:40px">${row('Albums', albums.map(albumCard).join(''))}${row('Music Videos', r.videos.map(v => wideCard(v)).join(''))}</div>`;
  page.querySelector('.tracks')._list = top;
  enhance(page);
  markPlaying(page);
  return { page };
}

export function playlist({ id }) {
  const page = el('<div class="page album-page" style="padding-top:0"></div>');
  const pl = S.user.playlists.find(p => p.id === id);
  if (!pl) { page.innerHTML = '<div class="empty">Not found</div>'; return { page }; }
  const tracks = pl.trackIds.map(byId).filter(Boolean);
  const cover = tracks.find(t => t.cover);
  page.innerHTML = `<button class="back-btn" data-back>${icon('back')}</button>
    <div class="album-head"><div class="blurbg" style="background-image:url('${cover ? '/cover/' + cover.cover : ''}')"></div>
      <div class="album-cover">${playlistCard({ ...pl, type: 'playlist' }).match(/<div class="art">([\s\S]*?)<div class="hover-info">/)[1]}</div>
      <div class="album-meta"><small>Playlist</small><h1>${esc(pl.name)}</h1><p>${tracks.length} songs</p>
        <div class="album-actions"><button class="btn btn-neon" data-play="${pl.id}" data-nav ${tracks.length ? '' : 'disabled'}>${icon('play')} Play</button><button class="btn btn-glass" data-shuffle="${pl.id}" data-nav>${icon('shuffle')} Shuffle</button><button class="btn btn-ghost" data-renamepl="${pl.id}">${icon('edit')} Rename</button><button class="btn btn-ghost" data-delpl="${pl.id}">${icon('trash')} Delete</button></div></div></div>
    ${tracks.length ? `<div class="tracks" data-list="playlist">${tracks.map((t, i) => trackRow(t, i)).join('')}</div>` : '<div class="empty"><h3>Empty playlist</h3><p>Add songs from any album with “Playlist”, or right-click a song.</p></div>'}`;
  const tl = page.querySelector('.tracks');
  if (tl) tl._list = tracks;
  wireImages(page);
  markPlaying(page);
  return { page };
}

// ============ STATS ============
export function stats() {
  const page = el('<div class="page"></div>');
  const U = S.user;
  const days = Object.entries(U.daily);
  const totalSecs = days.reduce((s, [, d]) => s + d.video + d.music, 0);
  const videoSecs = days.reduce((s, [, d]) => s + d.video, 0);
  const musicSecs = days.reduce((s, [, d]) => s + d.music, 0);
  const moviesWatched = S.library.movies.filter(m => isWatched(m.id)).length;
  const epsWatched = S.library.shows.reduce((s, sh) => s + sh.episodes.filter(e => isWatched(e.id)).length, 0);
  const songsPlayed = Object.values(U.plays).reduce((a, b) => a + b, 0);
  let streak = 0;
  for (let d = new Date(); ; d.setDate(d.getDate() - 1)) {
    const k = d.toISOString().slice(0, 10);
    const v = U.daily[k];
    if (v && v.video + v.music > 60) streak++;
    else if (streak || k !== new Date().toISOString().slice(0, 10)) break;
  }
  // 30 day chart
  const chart = [];
  for (let i = 29; i >= 0; i--) { const d = new Date(); d.setDate(d.getDate() - i); const k = d.toISOString().slice(0, 10); chart.push({ k, d, v: (U.daily[k] || {}).video || 0, m: (U.daily[k] || {}).music || 0 }); }
  const max = Math.max(1, ...chart.map(c => c.v + c.m));
  // genre donut
  const gsec = {};
  for (const [id, secs] of Object.entries(U.itemSecs)) {
    const it = byId(id);
    if (!it || it.type === 'track' || it.type === 'musicvideo') continue;
    const gs = genresOf(isEpisode(it) ? showOf(it) : it);
    for (const g of (gs.length ? gs.slice(0, 2) : ['Other'])) gsec[g] = (gsec[g] || 0) + secs;
  }
  const gTop = Object.entries(gsec).sort((a, b) => b[1] - a[1]).slice(0, 6);
  const gTotal = gTop.reduce((s, [, v]) => s + v, 0) || 1;
  const COLORS = ['var(--a1)', '#F2F0EC', '#8C8882', '#5B8CFF', '#FFB23D', '#4A4743'];
  let acc = 0;
  const conic = gTop.map(([, v], i) => { const a = acc; acc += v / gTotal * 360; return `${COLORS[i]} ${a}deg ${acc}deg`; }).join(', ');
  // top lists
  const showSecs = {};
  const movieSecs = {};
  const artistSecs = {};
  for (const [id, secs] of Object.entries(U.itemSecs)) {
    const it = byId(id);
    if (!it) continue;
    if (isEpisode(it)) showSecs[it.showId] = (showSecs[it.showId] || 0) + secs;
    else if (it.type === 'movie') movieSecs[id] = secs;
    else if (it.type === 'track' || it.type === 'musicvideo') artistSecs[it.artist] = (artistSecs[it.artist] || 0) + secs;
  }
  const topShows = Object.entries(showSecs).sort((a, b) => b[1] - a[1]).slice(0, 5);
  const topMovies = Object.entries(movieSecs).sort((a, b) => b[1] - a[1]).slice(0, 5);
  const topArtists = Object.entries(artistSecs).sort((a, b) => b[1] - a[1]).slice(0, 5);
  const topTracks = Object.entries(U.plays).sort((a, b) => b[1] - a[1]).slice(0, 5);
  const hrs = (s) => (s / 3600 >= 10 ? Math.round(s / 3600) : (s / 3600).toFixed(1));
  const tl = (list, f) => list.length ? `<div class="toplist">${list.map(([k, v], i) => f(k, v, i, list[0][1])).join('')}</div>` : '<p style="color:var(--dim)">Nothing yet — go watch something!</p>';
  const tlRow = (img, name, val, frac, i) => `<div class="tl"><span class="rk">${String(i + 1).padStart(2, '0')}</span>${img ? `<img src="${img}">` : '<div class="tl-ph"></div>'}<div class="tl-b"><b>${esc(name)}</b><div class="meter"><i style="width:${frac * 100}%"></i></div></div><small>${val}</small></div>`;

  page.innerHTML = `<div class="page-head"><div><h1 class="page-title">Your <span class="accent">Stats</span></h1><div class="page-sub">${esc(S.profile.name)}'s viewing & listening</div></div></div>
    <div class="stats-wrap">
      <div class="kpis">
        <div class="kpi" style="--i:0;--kc:var(--a1)">${icon('chart')}<small>Total time</small><b><span data-count="${hrs(totalSecs)}" data-dec="${totalSecs / 3600 < 10 ? 1 : 0}">0</span><em>hours</em></b></div>
        <div class="kpi" style="--i:1;--kc:var(--a2)">${icon('film')}<small>Movies watched</small><b><span data-count="${moviesWatched}">0</span></b></div>
        <div class="kpi" style="--i:2;--kc:var(--a3)">${icon('tv')}<small>Episodes watched</small><b><span data-count="${epsWatched}">0</span></b></div>
        <div class="kpi" style="--i:3;--kc:#39ff88">${icon('music')}<small>Songs played</small><b><span data-count="${songsPlayed}">0</span></b></div>
        <div class="kpi" style="--i:4;--kc:#ffb300">${icon('star')}<small>Day streak</small><b><span data-count="${streak}">0</span><em>days</em></b></div>
      </div>
      <div class="panels">
        <div class="panel"><h3>Last 30 days <span>${hrs(videoSecs)}h watching · ${hrs(musicSecs)}h listening</span></h3>
          <div class="bars">${chart.map((c, i) => `<div class="bar" style="--i:${i}" data-tip="${c.d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' })} · ${Math.round(c.v / 60)}m video · ${Math.round(c.m / 60)}m music"><i class="v" style="height:${c.v / max * 100}%"></i><i class="m" style="height:${c.m / max * 100}%"></i></div>`).join('')}</div>
          <div class="legend"><span><i style="background:var(--a1)"></i>Watching</span><span><i style="background:var(--a3)"></i>Listening</span></div></div>
        <div class="panel"><h3>Genres</h3>${gTop.length ? `<div class="donut" style="background:conic-gradient(${conic})"><span>${esc(gTop[0][0])}<small style="font-weight:400">${Math.round(gTop[0][1] / gTotal * 100)}%</small></span></div><div class="legend" style="flex-wrap:wrap;gap:10px 16px">${gTop.map(([g], i) => `<span><i style="background:${COLORS[i]}"></i>${esc(g)}</span>`).join('')}</div>` : '<p style="color:var(--dim)">Watch something with metadata to see genres.</p>'}</div>
      </div>
      <div class="panels" style="grid-template-columns:1fr 1fr">
        <div class="panel"><h3>Top shows</h3>${tl(topShows, (id, v, i, mx) => { const s = byId(id); return s ? tlRow(posterUrl(s, 'w154'), titleOf(s), hrs(v) + 'h', v / mx, i) : ''; })}</div>
        <div class="panel"><h3>Top movies</h3>${tl(topMovies, (id, v, i, mx) => { const s = byId(id); return s ? tlRow(posterUrl(s, 'w154'), titleOf(s), hrs(v) + 'h', v / mx, i) : ''; })}</div>
        <div class="panel"><h3>Top artists</h3>${tl(topArtists, (name, v, i, mx) => { const r = S.artists.find(a => a.title === name); return tlRow(r && r.cover ? '/cover/' + r.cover : null, name, hrs(v) + 'h', v / mx, i); })}</div>
        <div class="panel"><h3>Most played songs</h3>${tl(topTracks, (id, v, i, mx) => { const t = byId(id); return t ? tlRow(t.cover ? '/cover/' + t.cover : null, t.title + ' — ' + t.artist, v + '×', v / mx, i) : ''; })}</div>
      </div>
    </div>`;
  setTimeout(() => $$('[data-count]', page).forEach(n => countUp(n, +n.dataset.count, 1500, +(n.dataset.dec || 0))), 250);
  return { page };
}

// ============ SETTINGS ============
export function settings({ section } = {}) {
  const page = el('<div class="page"></div>');
  section = section || settings.section || 'library';
  settings.section = section;
  const secs = [['library', 'Library', 'disk'], ['metadata', 'Metadata', 'film'], ['playback', 'Playback', 'play'], ['subtitles', 'Subtitles', 'subs'], ['appearance', 'Appearance', 'star'], ['profiles', 'Profiles', 'settings'], ['about', 'About', 'info']];
  page.innerHTML = `<div class="page-head"><h1 class="page-title">Settings</h1></div>
    <div class="settings"><nav class="set-nav">${secs.map(([k, l, ic]) => `<button class="${k === section ? 'on' : ''}" data-sec="${k}">${icon(ic)} ${l}</button>`).join('')}</nav><div class="set-panel"></div></div>`;
  const panel = $('.set-panel', page);
  const st = S.settings;
  const save = async (patch) => { Object.assign(st, patch); S.settings = await window.ag.settings.set(patch); emit('settings'); };
  const toggle = (key, label, desc) => `<div class="set-row"><div class="lbl"><b>${label}</b><span>${desc}</span></div><button class="toggle ${st[key] ? 'on' : ''}" data-toggle="${key}"></button></div>`;

  const render = () => {
    panel.style.animation = 'none'; void panel.offsetWidth; panel.style.animation = '';
    if (section === 'library') {
      const F = st.folders;
      const folderRow = (k, label, ic) => `<div class="fm-row"><div class="ic">${icon(ic)}</div><div class="info"><b>${label}</b>${F[k].length ? F[k].map((f, i) => `<span class="fm-chip">${esc(f)}<button data-rmfolder="${k}:${i}" title="Remove">${icon('x')}</button></span>`).join('') : '<span class="none">No folder</span>'}</div><button class="btn btn-ghost btn-sm" data-addfolder="${k}">${icon('plus')} Add</button></div>`;
      panel.innerHTML = `<div class="set-group"><h3>Media folders</h3><div class="folder-map" style="margin:10px 0 18px">${folderRow('movies', 'Movies', 'film')}${folderRow('tv', 'TV Shows', 'tv')}${folderRow('music', 'Music & Music Videos', 'music')}</div>
        <div class="set-row"><div class="lbl"><b>Media disk</b><span>${st.root ? esc(st.root) : 'Not set'} — pick the disk root to auto-detect folders again</span></div><button class="btn btn-ghost btn-sm" data-pickroot>${icon('disk')} Choose disk</button></div></div>
        <div class="set-group"><h3>Scanning</h3><div class="set-row"><div class="lbl"><b>Rescan library</b><span>Last scan: ${S.library.scannedAt ? new Date(S.library.scannedAt).toLocaleString() : 'never'} · ${S.library.movies.length} movies, ${S.library.shows.length} shows, ${S.library.tracks.length} songs, ${S.library.musicVideos.length} music videos</span></div><button class="btn btn-neon btn-sm" data-rescan>${icon('refresh')} Scan now</button></div>
        <div class="set-row"><div class="lbl"><b>Automatic scanning</b><span>Afterglow rescans on launch and whenever the disk is plugged back in.</span></div></div></div>`;
    } else if (section === 'metadata') {
      panel.innerHTML = `<div class="set-group"><h3>TMDB</h3>
        <div class="set-row" style="flex-wrap:wrap"><div class="lbl" style="flex-basis:100%"><b>API key or read access token</b><span>Free at themoviedb.org → Settings → API. Used for posters, backdrops, logos, cast, episode names and trailers.</span></div>
          <input class="input" data-tmdbkey type="password" value="${esc(st.tmdbKey || '')}" placeholder="Paste your TMDB key" style="flex:1;font-family:var(--mono)"><button class="btn btn-neon btn-sm" data-testkey>Save & test</button></div>
        <div class="set-row"><div class="lbl"><b>Metadata language</b><span>Titles and descriptions</span></div><div class="select"><select data-setting="tmdbLanguage">${[['en-US', 'English'], ['sl-SI', 'Slovenščina'], ['hr-HR', 'Hrvatski'], ['de-DE', 'Deutsch'], ['it-IT', 'Italiano'], ['es-ES', 'Español'], ['fr-FR', 'Français']].map(([v, l]) => `<option value="${v}" ${st.tmdbLanguage === v ? 'selected' : ''}>${l}</option>`).join('')}</select>${icon('chev-d')}</div></div>
        <div class="set-row"><div class="lbl"><b>Refresh all metadata</b><span>Re-match every movie and show (keeps your manual matches)</span></div><button class="btn btn-ghost btn-sm" data-refreshmeta>${icon('refresh')} Refresh</button></div></div>`;
    } else if (section === 'playback') {
      panel.innerHTML = `<div class="set-group"><h3>Playback</h3>
        ${toggle('autoplayNext', 'Autoplay next episode', 'Shows a countdown near the end of an episode')}
        ${toggle('heroTrailers', 'Trailers on the home screen', 'Muted trailers fade in behind the featured title')}
        <div class="set-row"><div class="lbl"><b>Preferred audio language</b><span>Picked automatically when a file has several tracks</span></div>${langSelect('preferredAudioLang', st.preferredAudioLang)}</div>
        <div class="set-row"><div class="lbl"><b>Default subtitles</b><span>Turned on automatically when available</span></div>${langSelect('preferredSubLang', st.preferredSubLang, true)}</div></div>
        <div class="set-group"><h3>Formats</h3><div class="set-row"><div class="lbl"><b>How files are played</b><span>MP4/WebM play directly. MKV, AVI and files with AC3/DTS/TrueHD audio are repackaged on the fly with the bundled ffmpeg — video is copied untouched where possible and only re-encoded when your system can't decode it (e.g. Xvid/DivX, 10-bit H.264). HEVC support on this machine: <b style="color:${S.caps.hevc ? '#3DDC97' : '#FFB23D'}">${S.caps.hevc ? 'yes' : 'no (will transcode)'}</b></span></div></div></div>`;
    } else if (section === 'subtitles') {
      const ss = st.subtitleStyle;
      panel.innerHTML = `<div class="set-group"><h3>Subtitle style</h3>
        <div class="sub-preview"><div class="subs-layer"><span class="cue">The night is young — and so are we.</span></div></div>
        <div class="set-row"><div class="lbl"><b>Size</b><span>${ss.size}%</span></div><input type="range" min="60" max="180" step="10" value="${ss.size}" data-substyle="size" style="width:220px;--v:${(ss.size - 60) / 120 * 100}%"></div>
        <div class="set-row"><div class="lbl"><b>Background</b></div><div class="chips" style="flex:none">${[['shadow', 'Drop shadow'], ['box', 'Box'], ['neon', 'Accent glow']].map(([v, l]) => `<button class="chip ${ss.background === v ? 'on' : ''}" data-substyle="background" data-v="${v}">${l}</button>`).join('')}</div></div>
        <div class="set-row"><div class="lbl"><b>Font</b></div><div class="chips" style="flex:none">${[['sans', 'Sans'], ['serif', 'Serif']].map(([v, l]) => `<button class="chip ${ss.font === v ? 'on' : ''}" data-substyle="font" data-v="${v}">${l}</button>`).join('')}</div></div>
        <div class="set-row"><div class="lbl"><b>Colour</b></div><div class="swatches">${['#ffffff', '#ffe066', '#7df9ff', '#ff9ad5', '#b8ffb0'].map(c => `<button class="swatch ${ss.color === c ? 'on' : ''}" data-substyle="color" data-v="${c}" style="background:${c};--sc:${c}"></button>`).join('')}</div></div></div>`;
      applySubStyle($('.sub-preview .subs-layer', panel));
    } else if (section === 'appearance') {
      const accents = [['ember', '#FF6A3D'], ['signal', '#5B8CFF'], ['sodium', '#FFB23D'], ['mint', '#3DDC97'], ['rose', '#FF5A78']];
      panel.innerHTML = `<div class="set-group"><h3>Look & feel</h3>
        <div class="set-row"><div class="lbl"><b>Accent</b><span>The one colour used for progress, tags and the visualizer</span></div><div class="swatches">${accents.map(([k, a]) => `<button class="swatch ${(st.accent || 'ember') === k ? 'on' : ''}" data-accent="${k}" title="${k}" style="background:${a}"></button>`).join('')}</div></div>
        <div class="set-row"><div class="lbl"><b>Animations</b><span>Reduced keeps things snappy on slower machines</span></div><div class="chips" style="flex:none">${[['full', 'Full'], ['reduced', 'Reduced']].map(([v, l]) => `<button class="chip ${st.animations === v ? 'on' : ''}" data-anim="${v}">${l}</button>`).join('')}</div></div></div>`;
    } else if (section === 'profiles') {
      panel.innerHTML = `<div class="set-group"><h3>Profiles</h3>${S.profiles.map(p => `<div class="set-row"><div class="avatar-btn" style="background:${p.color};margin:0;width:44px;height:44px;border-radius:12px"><svg style="font-size:26px"><use href="#av-${p.avatar}"/></svg></div><div class="lbl"><b>${esc(p.name)}${p.id === S.profile.id ? ' <small style="color:var(--a3)">· current</small>' : ''}</b><span>${p.kids ? 'Kids profile — hides R / TV-MA titles' : 'Standard profile'}</span></div><button class="btn btn-ghost btn-sm" data-editprof="${p.id}">${icon('edit')} Edit</button></div>`).join('')}
        <div class="set-row"><button class="btn btn-ghost btn-sm" data-go="profiles">${icon('logout')} Switch profile</button></div></div>`;
    } else if (section === 'about') {
      panel.innerHTML = `<div class="set-group"><h3>About</h3><div class="set-row"><div class="lbl"><b class="brand-word" style="font-size:30px">afterglow<i>.</i></b><span>Version ${esc(S.info.version)} · ${esc(S.info.platform)} · Metadata and images provided by TMDB (this product uses the TMDB API but is not endorsed or certified by TMDB).</span></div></div>
        <div class="set-row"><div class="lbl"><b>Keyboard & controller</b><span>Arrows / D-pad to move · Enter / A to select · Esc / B back · Space / Start play-pause · J/L or LB/RB seek · F fullscreen · S subtitles · N next · Ctrl+K or Y search</span></div></div></div>`;
    }
  };
  page.addEventListener('click', async (e) => {
    const t = e.target;
    const sec = t.closest('[data-sec]');
    if (sec) { section = settings.section = sec.dataset.sec; $$('[data-sec]', page).forEach(b => b.classList.toggle('on', b === sec)); render(); return; }
    const tg = t.closest('[data-toggle]');
    if (tg) { const k = tg.dataset.toggle; await save({ [k]: !st[k] }); tg.classList.toggle('on', st[k]); return; }
    const af = t.closest('[data-addfolder]');
    if (af) { const p = await window.ag.pickFolder('Choose folder'); if (p) { const F = { ...st.folders }; F[af.dataset.addfolder] = [...new Set([...F[af.dataset.addfolder], p])]; await save({ folders: F }); render(); } return; }
    const rf = t.closest('[data-rmfolder]');
    if (rf) { const [k, i] = rf.dataset.rmfolder.split(':'); const F = { ...st.folders }; F[k] = F[k].filter((_, j) => j !== +i); await save({ folders: F }); render(); return; }
    if (t.closest('[data-pickroot]')) {
      const root = await window.ag.pickFolder('Choose your media disk');
      if (root) { const F = await window.ag.library.detect(root); await save({ root, folders: F }); render(); toast(`Found ${F.movies.length + F.tv.length + F.music.length} media folder(s)`, 'disk'); }
      return;
    }
    if (t.closest('[data-rescan]')) { const r = await window.ag.library.scan(); if (r && r.error) toast(r.error === 'offline' ? 'Disk not connected' : r.error, 'disk'); return; }
    if (t.closest('[data-testkey]')) {
      const key = $('[data-tmdbkey]', panel).value.trim();
      const r = await window.ag.tmdb.test(key);
      if (r.ok) { await save({ tmdbKey: key }); toast('TMDB connected — fetching artwork…', 'check'); } else toast('That key didn\'t work (' + r.error + ')', 'x');
      return;
    }
    if (t.closest('[data-refreshmeta]')) { window.ag.meta.refresh(); toast('Refreshing metadata in the background', 'refresh'); return; }
    const ss = t.closest('[data-substyle]');
    if (ss && ss.dataset.v) { await save({ subtitleStyle: { ...st.subtitleStyle, [ss.dataset.substyle]: ss.dataset.v } }); render(); return; }
    const ac = t.closest('[data-accent]');
    if (ac) { await save({ accent: ac.dataset.accent }); document.body.dataset.accent = ac.dataset.accent; render(); return; }
    const an = t.closest('[data-anim]');
    if (an) { await save({ animations: an.dataset.anim }); document.body.classList.toggle('reduced', an.dataset.anim === 'reduced'); render(); return; }
    const ep = t.closest('[data-editprof]');
    if (ep) { A.editProfile(S.profiles.find(p => p.id === ep.dataset.editprof), render); }
  });
  page.addEventListener('input', async (e) => {
    if (e.target.matches('[data-substyle=size]')) {
      const v = +e.target.value;
      e.target.style.setProperty('--v', (v - 60) / 120 * 100 + '%');
      st.subtitleStyle = { ...st.subtitleStyle, size: v };
      applySubStyle($('.sub-preview .subs-layer', panel));
      e.target.closest('.set-row').querySelector('.lbl span').textContent = v + '%';
      debouncedSave({ subtitleStyle: st.subtitleStyle });
    }
  });
  const debouncedSave = debounce(save, 400);
  page.addEventListener('change', (e) => { const k = e.target.dataset.setting; if (k) save({ [k]: e.target.value }); });
  render();
  return { page };
}

function langSelect(key, val, withOff) {
  const L = [['en', 'English'], ['sl', 'Slovenian'], ['hr', 'Croatian'], ['sr', 'Serbian'], ['de', 'German'], ['it', 'Italian'], ['es', 'Spanish'], ['fr', 'French'], ['ja', 'Japanese']];
  return `<div class="select"><select data-setting="${key}">${withOff ? `<option value="" ${!val ? 'selected' : ''}>Off</option>` : ''}${L.map(([v, l]) => `<option value="${v}" ${val === v ? 'selected' : ''}>${l}</option>`).join('')}</select>${icon('chev-d')}</div>`;
}

export { posterCard, cardFor };
