// Card / row builders shared by all views.
import { S, titleOf, yearOf, posterUrl, backdropUrl, logoUrl, stillUrl, metaOf, progFrac, isWatched, showWatched, epCode, epTitle, showOf, isEpisode } from './state.js';
import { esc, icon, phGradient, stagger, wireImages } from './util.js';

export const A = {}; // actions registered by app.js: go, back, play, open, search, refresh

function placeholder(title, sub, ic) {
  return `<div class="ph" style="--ph:${phGradient(title)}">${icon(ic)}<b>${esc(title)}</b>${sub ? `<span>${esc(sub)}</span>` : ''}</div>`;
}

export function posterCard(item, opts = {}) {
  const t = titleOf(item);
  const y = yearOf(item);
  const m = metaOf(item);
  const img = posterUrl(item);
  const isShow = item.type === 'show';
  const watched = isShow ? showWatched(item) : isWatched(item.id);
  const p = !isShow ? progFrac(item.id) : 0;
  const fresh = item.added && Date.now() - item.added < 14 * 864e5;
  const sub = isShow ? `${item.seasons.length} season${item.seasons.length > 1 ? 's' : ''}` : y;
  return `<div class="card" data-open="${item.id}" tabindex="-1">
    <div class="art">${img ? `<img data-fade loading="lazy" src="${img}" alt="">` : placeholder(t, y, isShow ? 'tv' : 'film')}
      ${fresh && !watched ? '<span class="badge">NEW</span>' : ''}
      ${watched ? `<span class="watched">${icon('check')}</span>` : ''}
      ${p > 0.02 && p < 0.95 ? `<div class="prog"><i style="width:${p * 100}%"></i></div>` : ''}
      <div class="hover-info"><button class="hi-play" data-play="${item.id}" title="Play">${icon('play')}</button>
        <div class="hi-title">${esc(t)}</div>
        <div class="hi-meta">${m && m.rating ? `<span class="rating">${icon('star')}${m.rating.toFixed(1)}</span>` : ''}<span>${esc(sub)}</span>${m && m.genres && m.genres[0] ? `<span>${esc(m.genres[0])}</span>` : ''}</div>
      </div>
    </div>
    ${opts.caption ? `<div class="caption">${esc(t)}<small>${esc(sub)}</small></div>` : ''}
  </div>`;
}

// landscape card for continue watching / episodes / music videos
export function wideCard(item, opts = {}) {
  let img, title, sub, logo = null, ic = 'film';
  if (isEpisode(item)) {
    const show = showOf(item);
    img = stillUrl(item) || backdropUrl(show, 'w780');
    title = titleOf(show);
    sub = `${opts.upNext ? 'Up next · ' : ''}${epCode(item)} · ${epTitle(item)}`;
    ic = 'tv';
  } else if (item.type === 'musicvideo') {
    img = null; title = item.title; sub = item.artist; ic = 'music';
  } else {
    img = backdropUrl(item, 'w780');
    title = titleOf(item);
    logo = logoUrl(item);
    sub = yearOf(item);
  }
  const p = progFrac(item.id);
  const clickAttr = opts.play || item.type === 'musicvideo' ? `data-play="${item.id}"` : `data-open="${item.id}"`;
  return `<div class="card wide" ${clickAttr} tabindex="-1">
    <div class="art">${img ? `<img data-fade loading="lazy" src="${img}" alt="">` : placeholder(title, sub, ic)}
      ${p > 0.02 && p < 0.97 ? `<div class="prog"><i style="width:${p * 100}%"></i></div>` : ''}
      <div class="hover-info"><button class="hi-play" data-play="${item.id}">${icon('play')}</button></div>
    </div>
    <div class="caption">${esc(title)}<small>${esc(sub)}</small></div></div>`;
}

export function albumCard(a) {
  return `<div class="card square" data-open="${a.id}" tabindex="-1">
    <div class="art">${a.cover ? `<img data-fade loading="lazy" src="/cover/${a.cover}" alt="">` : placeholder(a.title, a.artist, 'music')}
      <div class="hover-info"><button class="hi-play" data-play="${a.id}">${icon('play')}</button></div></div>
    <div class="caption">${esc(a.title)}<small>${esc(a.artist)}${a.year ? ' · ' + a.year : ''}</small></div></div>`;
}

export function artistCard(r) {
  return `<div class="card circle" data-open="${r.id}" tabindex="-1">
    <div class="art">${r.cover ? `<img data-fade loading="lazy" src="/cover/${r.cover}" alt="">` : placeholder(r.title, '', 'music')}</div>
    <div class="caption">${esc(r.title)}<small>${r.tracks.length} song${r.tracks.length === 1 ? '' : 's'}</small></div></div>`;
}

export function playlistCard(pl) {
  const covers = [...new Set(pl.trackIds.map(id => S.index.get(id)).filter(Boolean).map(t => t.cover).filter(Boolean))].slice(0, 4);
  const art = covers.length >= 4 ? `<div style="display:grid;grid-template-columns:1fr 1fr;width:100%;height:100%">${covers.map(c => `<img src="/cover/${c}" style="width:100%;height:100%;object-fit:cover">`).join('')}</div>`
    : covers.length ? `<img data-fade src="/cover/${covers[0]}">` : placeholder(pl.name, '', 'list');
  return `<div class="card square" data-open="${pl.id}" tabindex="-1"><div class="art">${art}<div class="hover-info"><button class="hi-play" data-play="${pl.id}">${icon('play')}</button></div></div>
    <div class="caption">${esc(pl.name)}<small>${pl.trackIds.length} songs</small></div></div>`;
}

export function cardFor(item, opts) {
  if (!item) return '';
  if (item.type === 'album') return albumCard(item);
  if (item.type === 'artist') return artistCard(item);
  if (item.type === 'musicvideo' || isEpisode(item)) return wideCard(item, opts);
  if (item.type === 'playlist') return playlistCard(item);
  return posterCard(item, opts);
}

export function row(title, cardsHtml, opts = {}) {
  if (!cardsHtml) return '';
  return `<section class="row">
    <div class="row-head"><h3 class="row-title">${esc(title)}</h3>${opts.more ? `<a class="row-more" data-go="${opts.more}">Explore all ${icon('chev-r')}</a>` : ''}</div>
    <button class="row-arrow l" data-scroll="-1" tabindex="-1">${icon('back')}</button>
    <div class="row-track">${cardsHtml}</div>
    <button class="row-arrow r" data-scroll="1" tabindex="-1">${icon('chev-r')}</button>
  </section>`;
}

export function enhance(root) {
  wireImages(root);
  root.querySelectorAll('.row-track, .grid').forEach(stagger);
}

export function trackRow(t, i, opts = {}) {
  const liked = S.user && S.user.likes.includes(t.id);
  return `<div class="trk" data-track="${t.id}" data-i="${i}" tabindex="-1">
    <span class="n">${opts.num != null ? opts.num : i + 1}</span>
    <div class="t">${opts.cover !== false ? (t.cover ? `<img loading="lazy" src="/cover/${t.cover}">` : '<div class="mini-ph"></div>') : ''}<div><b>${esc(t.title)}</b><span>${esc(t.artist)}</span></div></div>
    <span class="al">${esc(t.album || '')}</span>
    <button class="lk ${liked ? 'on' : ''}" data-like="${t.id}" title="Like">${icon(liked ? 'heart-f' : 'heart')}</button>
    <span class="d">${t.duration ? fmt(t.duration) : ''}</span></div>`;
}
const fmt = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
