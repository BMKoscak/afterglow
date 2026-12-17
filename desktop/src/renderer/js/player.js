// Full-screen video player: direct play or ffmpeg stream with offset seeking, audio/subtitle tracks,
// custom subtitle renderer, next-episode countdown, episode drawer, progress + stats tracking.
import { S, mediaUrl, titleOf, epTitle, epCode, showOf, isEpisode, nextEpisode, saveProgress, tick, prog, stillUrl, backdropUrl, epMeta, progFrac, isWatched, emit } from './state.js';
import { $, esc, icon, el, fmtTime, toast } from './util.js';
import { pushKeys } from './nav.js';
import { pauseMusic } from './music.js';

let P = null; // active session

const LANG = { eng: 'English', en: 'English', slv: 'Slovenian', sl: 'Slovenian', hrv: 'Croatian', hr: 'Croatian', srp: 'Serbian', ger: 'German', deu: 'German', de: 'German', fre: 'French', fra: 'French', fr: 'French', spa: 'Spanish', es: 'Spanish', ita: 'Italian', it: 'Italian', jpn: 'Japanese', ja: 'Japanese', kor: 'Korean', rus: 'Russian', por: 'Portuguese', pol: 'Polish', dut: 'Dutch', nld: 'Dutch', swe: 'Swedish', chi: 'Chinese', zho: 'Chinese', und: 'Unknown' };
const langName = (l) => (l && (LANG[l.toLowerCase()] || l.toUpperCase())) || 'Unknown';
const chLabel = (c) => (c >= 8 ? '7.1' : c >= 6 ? '5.1' : c === 1 ? 'Mono' : 'Stereo');

export const playerOpen = () => !!P;

export async function playVideo(item, opts = {}) {
  if (P) await closePlayer(true);
  pauseMusic();
  const root = $('#player');
  root.classList.remove('hidden', 'idle');
  root.innerHTML = `
    <video playsinline preload="auto"></video>
    <div class="subs-layer"></div>
    <div class="p-center"><div class="p-spin"></div></div>
    <div class="p-seekflash l">${icon('rew')}<span>10</span></div><div class="p-seekflash r"><span>10</span>${icon('fwd')}</div>
    <div class="p-ui">
      <div class="p-top">
        <button class="icon-btn" data-act="close" title="Back (Esc)">${icon('back')}</button>
        <div class="p-title"></div>
        <span class="p-badge"></span>
      </div>
      <div class="p-bottom">
        <div class="seek"><div class="rail"><div class="buf"></div><div class="fill"></div><div class="knob"></div></div><div class="tip">0:00</div></div>
        <div class="p-controls">
          <button class="icon-btn big" data-act="toggle" title="Play/Pause (Space)">${icon('pause')}</button>
          <button class="icon-btn" data-act="rew" title="Back 10s (←)">${icon('rew')}</button>
          <button class="icon-btn" data-act="fwd" title="Forward 10s (→)">${icon('fwd')}</button>
          <div class="vol"><button class="icon-btn" data-act="mute" title="Mute (M)">${icon('vol')}</button><input type="range" min="0" max="1" step="0.01" value="1"></div>
          <span class="p-time">0:00 / 0:00</span>
          <span class="p-spacer"></span>
          <button class="icon-btn hidden" data-act="next" title="Next episode (N)">${icon('next')}</button>
          <button class="icon-btn hidden" data-act="eps" title="Episodes">${icon('list')}</button>
          <button class="icon-btn" data-act="tracks" title="Audio & subtitles (S)">${icon('subs')}</button>
          <button class="icon-btn" data-act="speed" title="Speed">${icon('speed')}</button>
          <button class="icon-btn" data-act="fs" title="Fullscreen (F)">${icon('full')}</button>
        </div>
      </div>
    </div>`;
  const video = $('video', root);
  P = {
    item, opts, root, video, plan: null, offset: 0, mode: 'direct', audioIdx: 0, sub: null, cues: [], cueIdx: 0,
    forceStream: false, caps: { ...S.caps }, lastT: 0, playedSecs: 0, saveTimer: null, idleTimer: null, nextShown: false, nextTimer: null,
    volume: +(localStorage.getItem('ag.vol') || 1), menus: null, closing: false
  };
  video.volume = P.volume;
  $('.vol input', root).value = P.volume;
  setRange($('.vol input', root));
  renderTitle();
  wireUi();
  P.unkeys = pushKeys(onKey);
  window.ag.win.keepAwake(true);

  const plan = await window.ag.plan(item.id, P.caps);
  if (!P || P.item !== item) return;
  if (plan.error) return showError(plan.error === 'offline' ? 'Media disk not connected' : 'Can\'t play this file', plan.error === 'offline' ? 'Plug in your media disk and try again.' : plan.error);
  P.plan = plan;
  // audio track preference
  const pref = (S.settings.preferredAudioLang || '').toLowerCase();
  if (plan.audio && plan.audio.length > 1 && pref) {
    const m = plan.audio.find(a => a.lang && (a.lang.toLowerCase().startsWith(pref) || langName(a.lang).toLowerCase().startsWith(pref)));
    if (m) P.audioIdx = m.index;
  }
  badge();
  // start position
  let start = 0;
  if (opts.start != null) start = opts.start;
  else if (!opts.fromStart) { const p = prog(item.id); if (p && !p.watched && p.pos > 30) start = Math.max(0, p.pos - 4); }
  load(start, true);
  // subtitles: preferred language
  const subPref = (S.settings.preferredSubLang || '').toLowerCase();
  if (subPref) {
    const s = subtitleList().find(x => (x.lang || '').toLowerCase().startsWith(subPref) || (x.label || '').toLowerCase().startsWith(subPref));
    if (s) selectSub(s.key);
  }
  if (isEpisode(item)) { $('[data-act=eps]', root).classList.remove('hidden'); if (nextEpisode(item)) $('[data-act=next]', root).classList.remove('hidden'); }
  else if (opts.queue && opts.queue.length) $('[data-act=next]', root).classList.remove('hidden');
}

function renderTitle() {
  const it = P.item;
  let html;
  if (isEpisode(it)) html = `${esc(titleOf(it))}<small>${epCode(it)} · ${esc(epTitle(it))}</small>`;
  else if (it.type === 'musicvideo') html = `${esc(it.title)}<small>${esc(it.artist)}</small>`;
  else html = `${esc(titleOf(it))}<small>${esc(S.meta.movies[it.id] && S.meta.movies[it.id].year || it.year || '')}</small>`;
  $('.p-title', P.root).innerHTML = html;
}

function badge() {
  const pl = P.plan;
  const direct = P.mode === 'direct';
  let txt = direct ? 'DIRECT PLAY' : (pl.video && pl.video.transcode ? 'TRANSCODE' : 'REMUX');
  if (pl.video) txt += ` · ${pl.video.height >= 2000 ? '4K' : pl.video.height >= 1000 ? '1080p' : pl.video.height >= 700 ? '720p' : (pl.video.height || '?') + 'p'}${pl.video.hdr ? ' HDR' : ''} · ${pl.video.codec.toUpperCase()}`;
  $('.p-badge', P.root).textContent = txt;
}

function useStream() {
  return P.forceStream || P.plan.mode === 'stream' || (P.plan.audio && P.plan.audio.length > 1 && P.audioIdx !== 0);
}

async function load(start, first = false) {
  const v = P.video;
  const session = P;
  const wasPaused = !first && v.paused;
  spinner(true);
  if (!useStream()) {
    P.mode = 'direct';
    P.offset = 0;
    if (!v.src || !v.src.includes('/media?')) {
      v.src = mediaUrl('media', { id: P.item.id });
      v.addEventListener('loadedmetadata', () => { if (start) v.currentTime = start; }, { once: true });
    } else v.currentTime = start;
  } else {
    P.mode = 'stream';
    // copied video can only start on a keyframe: ask where that is so the clock stays exact
    if (start > 0.5 && P.plan.video && !P.plan.video.transcode) {
      try { start = (await (await fetch(mediaUrl('keyframe', { id: P.item.id, t: start.toFixed(3) }))).json()).t; } catch { /* use requested */ }
      if (P !== session) return;
    }
    P.offset = start;
    // nudge just past the keyframe so ffmpeg doesn't snap back to the previous one on rounding
    v.src = mediaUrl('stream', { id: P.item.id, start: (start > 0 && P.plan.video && !P.plan.video.transcode ? start + 0.03 : start).toFixed(3), audio: P.audioIdx, hevc: P.caps.hevc ? 1 : 0, av1: P.caps.av1 ? 1 : 0 });
  }
  P.lastT = start;
  badge();
  if (!wasPaused) v.play().catch(() => {});
}

const now = () => { if (!P) return 0; const t = P.offset + P.video.currentTime; const D = P.plan && P.plan.duration; return D ? Math.min(t, D) : t; };
const dur = () => (P && (P.plan && P.plan.duration)) || (P && isFinite(P.video.duration) ? P.video.duration : 0);

function seekTo(t) {
  if (!P || !P.plan) return;
  const D = dur();
  t = Math.max(0, Math.min(D ? D - 0.5 : t, t));
  if (P.mode === 'direct') { P.video.currentTime = t; return; }
  const b = P.video.buffered;
  for (let i = 0; i < b.length; i++) {
    if (t >= P.offset + b.start(i) && t <= P.offset + b.end(i) - 0.5) { P.video.currentTime = t - P.offset; return; }
  }
  // restart the stream at the new position; coalesce rapid presses into one restart
  P.pendingSeek = t;
  showTime(t);
  clearTimeout(P.seekTimer);
  P.seekTimer = setTimeout(() => { if (P && P.pendingSeek != null) { const x = P.pendingSeek; P.pendingSeek = null; load(x); } }, 320);
}

function showTime(t) {
  const D = dur();
  const seek = $('.seek', P.root);
  const p = D ? t / D : 0;
  $('.fill', seek).style.width = (p * 100) + '%';
  $('.knob', seek).style.left = (p * 100) + '%';
  $('.p-time', P.root).textContent = `${fmtTime(t)} / ${fmtTime(D)}`;
}

function spinner(on) { const s = $('.p-center', P.root); if (s) s.innerHTML = on ? '<div class="p-spin"></div>' : '<div class="p-flash"></div>'; }

function flash(ic) {
  const c = $('.p-center', P.root);
  c.innerHTML = `<div class="p-flash">${icon(ic)}</div>`;
  requestAnimationFrame(() => $('.p-flash', c).classList.add('go'));
}

function seekFlash(dir) {
  const f = $(`.p-seekflash.${dir}`, P.root);
  f.classList.remove('go'); void f.offsetWidth; f.classList.add('go');
}

function wireUi() {
  const { root, video } = P;
  const seek = $('.seek', root);
  const playIcon = $('[data-act=toggle] use', root);

  video.addEventListener('playing', () => { spinner(false); playIcon.setAttribute('href', '#i-pause'); });
  video.addEventListener('pause', () => { playIcon.setAttribute('href', '#i-play'); persist(); });
  video.addEventListener('play', () => playIcon.setAttribute('href', '#i-pause'));
  video.addEventListener('waiting', () => spinner(true));
  video.addEventListener('seeking', () => spinner(true));
  video.addEventListener('seeked', () => spinner(false));
  video.addEventListener('canplay', () => spinner(false));
  video.addEventListener('ended', onEnded);
  video.addEventListener('error', onVideoError);
  video.addEventListener('timeupdate', onTime);

  // seek bar
  let dragging = false;
  const pct = (e) => { const r = $('.rail', seek).getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); };
  seek.addEventListener('pointermove', (e) => {
    const p = pct(e);
    const tip = $('.tip', seek);
    tip.style.left = (p * 100) + '%';
    tip.textContent = fmtTime(p * dur());
    if (dragging) { $('.fill', seek).style.width = (p * 100) + '%'; $('.knob', seek).style.left = (p * 100) + '%'; }
  });
  seek.addEventListener('pointerdown', (e) => { dragging = true; seek.classList.add('drag'); seek.setPointerCapture(e.pointerId); });
  seek.addEventListener('pointerup', (e) => { if (!dragging) return; dragging = false; seek.classList.remove('drag'); seekTo(pct(e) * dur()); });
  P.isDragging = () => dragging;

  // volume
  const vol = $('.vol input', root);
  vol.addEventListener('input', () => { setVolume(+vol.value); });

  root.addEventListener('click', (e) => {
    const b = e.target.closest('[data-act]');
    if (b) { e.stopPropagation(); return act(b.dataset.act, b); }
    if (e.target.closest('.p-menu, .p-eps, .next-card, .p-error')) return;
    if (P.menus) { closeMenus(); return; }
    if (e.target === video || e.target.closest('.p-center') || e.target.classList.contains('p-ui')) {
      clearTimeout(P.clickT);
      P.clickT = setTimeout(() => act('toggle'), 220);
    }
  });
  root.addEventListener('dblclick', (e) => { if (e.target.closest('.p-bottom, .p-top, .p-menu, .p-eps')) return; clearTimeout(P.clickT); act('fs'); });
  root.addEventListener('mousemove', wake);
  root.addEventListener('wheel', (e) => { if (e.target.closest('.p-menu, .p-eps')) return; setVolume(P.video.volume - Math.sign(e.deltaY) * 0.05); wake(); }, { passive: true });
  P.offFs = window.ag.win.onFullscreen((on) => { const u = $('[data-act=fs] use', root); if (u) u.setAttribute('href', on ? '#i-unfull' : '#i-full'); });
  wake();
}

function setRange(r) { r.style.setProperty('--v', (r.value / r.max * 100) + '%'); }

function setVolume(v) {
  v = Math.max(0, Math.min(1, v));
  P.video.volume = v;
  P.video.muted = v === 0;
  localStorage.setItem('ag.vol', v);
  const r = $('.vol input', P.root);
  r.value = v; setRange(r);
  $('[data-act=mute] use', P.root).setAttribute('href', v === 0 ? '#i-mute' : '#i-vol');
}

function wake() {
  if (!P) return;
  P.root.classList.remove('idle');
  clearTimeout(P.idleTimer);
  P.idleTimer = setTimeout(() => { if (P && !P.video.paused && !P.menus && !P.isDragging()) P.root.classList.add('idle'); }, 3000);
}

function onTime() {
  if (!P || !P.plan) return;
  const t = now(), D = dur();
  // stats: count real playback only
  const dt = t - P.lastT;
  if (dt > 0 && dt < 2.5 && !P.video.paused) P.playedSecs += dt;
  P.lastT = t;
  if (P.playedSecs >= 15) { tick(P.item.id, P.item.type === 'musicvideo' ? 'music' : 'video', Math.round(P.playedSecs)); P.playedSecs = 0; }
  if (P.pendingSeek != null) return;
  if (!P.isDragging()) {
    const seek = $('.seek', P.root);
    const p = D ? t / D : 0;
    $('.fill', seek).style.width = (p * 100) + '%';
    $('.knob', seek).style.left = (p * 100) + '%';
    const b = P.video.buffered;
    if (b.length && D) $('.buf', seek).style.width = Math.min(100, (P.offset + b.end(b.length - 1)) / D * 100) + '%';
  }
  $('.p-time', P.root).textContent = `${fmtTime(t)} / ${fmtTime(D)}`;
  renderSubs(t);
  if (!P.saveTimer) P.saveTimer = setTimeout(() => { P && (P.saveTimer = null, persist()); }, 10000);
  // next episode prompt
  const nxt = upNext();
  if (nxt && D > 120 && t > D - 32 && !P.nextShown && S.settings.autoplayNext) showNextCard(nxt);
}

function upNext() {
  if (isEpisode(P.item)) return nextEpisode(P.item);
  if (P.opts.queue && P.opts.queue.length) return P.opts.queue[0];
  return null;
}

function persist() {
  if (!P || !P.plan) return;
  const t = now(), D = dur();
  if (D && t > 5) saveProgress(P.item.id, t, D);
}

async function onEnded() {
  if (!P) return;
  const D = dur();
  await saveProgress(P.item.id, D, D, true);
  emit('user');
  const n = upNext();
  if (n && (S.settings.autoplayNext || P.opts.queue)) return playNext();
  closePlayer();
}

function playNext() {
  const n = upNext();
  if (!n) return;
  const queue = P.opts.queue ? P.opts.queue.slice(1) : undefined;
  persist();
  playVideo(n, { fromStart: !isEpisode(n) || !prog(n.id) || prog(n.id).watched, queue });
}

function showNextCard(n) {
  P.nextShown = true;
  let left = 15;
  const img = isEpisode(n) ? stillUrl(n) : null;
  const card = el(`<div class="next-card">
    <div class="nc-img" style="background-image:url('${img || ''}')"></div>
    <div class="nc-body"><small>Up next</small><b>${esc(isEpisode(n) ? epCode(n) + ' · ' + epTitle(n) : n.title)}</b>
      <div style="display:flex;gap:10px;align-items:center">
        <div class="ring"><svg viewBox="0 0 44 44"><circle class="bgc" cx="22" cy="22" r="19"/><circle class="fgc" cx="22" cy="22" r="19" stroke-dasharray="119.4" stroke-dashoffset="0"/></svg><span>${left}</span></div>
        <button class="btn btn-sm btn-primary" data-act="next">${icon('play')} Play now</button>
        <button class="icon-btn" data-act="dismiss-next" title="Dismiss">${icon('x')}</button>
      </div></div></div>`);
  P.root.appendChild(card);
  const fg = $('.fgc', card), num = $('.ring span', card);
  P.nextTimer = setInterval(() => {
    left--;
    num.textContent = left;
    fg.style.strokeDashoffset = (119.4 * (1 - left / 15)).toFixed(1);
    if (left <= 0) { clearInterval(P.nextTimer); playNext(); }
  }, 1000);
}

function act(a, btn) {
  if (!P) return;
  const v = P.video;
  wake();
  switch (a) {
    case 'close': return closePlayer();
    case 'toggle': if (v.paused) { v.play(); flash('play'); } else { v.pause(); flash('pause'); } break;
    case 'rew': seekTo((P.pendingSeek ?? now()) - 10); seekFlash('l'); break;
    case 'fwd': seekTo((P.pendingSeek ?? now()) + 10); seekFlash('r'); break;
    case 'mute': setVolume(v.volume > 0 ? 0 : (+localStorage.getItem('ag.lastvol') || 1)); if (v.volume) localStorage.setItem('ag.lastvol', v.volume); break;
    case 'fs': window.ag.win.fullscreen(); break;
    case 'next': clearInterval(P.nextTimer); return playNext();
    case 'dismiss-next': clearInterval(P.nextTimer); $('.next-card', P.root)?.remove(); break;
    case 'tracks': return toggleMenu('tracks');
    case 'speed': return toggleMenu('speed');
    case 'eps': return toggleEpisodes();
    case 'audio': {
      const idx = +btn.dataset.idx;
      if (idx === P.audioIdx) return;
      P.audioIdx = idx;
      load(now());
      closeMenus();
      toast('Audio: ' + btn.dataset.label, 'vol');
      break;
    }
    case 'sub': selectSub(btn.dataset.key || null); closeMenus(); break;
    case 'rate': v.playbackRate = +btn.dataset.rate; closeMenus(); toast(`Speed ${btn.dataset.rate}×`, 'speed'); break;
    case 'ep': return playVideo(S.index.get(btn.dataset.id), {});
  }
}

function closeMenus() { if (P.menus) { P.menus.remove(); P.menus = null; } }

function subtitleList() {
  const emb = (P.plan.subs || []).filter(s => s.text).map(s => ({ key: s.key, lang: s.lang, label: (s.label || langName(s.lang)) + (s.forced ? ' (Forced)' : ''), src: 'Embedded' }));
  const ext = (P.item.subs || []).map(s => ({ key: s.key, lang: s.lang, label: s.label || 'External', src: s.format.toUpperCase() }));
  return [...ext, ...emb];
}

function toggleMenu(kind) {
  if (P.menus) { const same = P.menus.dataset.kind === kind; closeMenus(); if (same) return; }
  let html;
  if (kind === 'tracks') {
    const audio = P.plan.audio || [];
    const subs = subtitleList();
    const imageSubs = (P.plan.subs || []).filter(s => !s.text).length;
    html = `<div class="p-menu two" data-kind="tracks"><div><h5>Audio</h5>
      ${audio.length ? audio.map(a => `<button class="p-opt ${a.index === P.audioIdx ? 'on' : ''}" data-act="audio" data-idx="${a.index}" data-label="${esc(a.title || (a.lang ? langName(a.lang) : 'Track ' + (a.index + 1)))}">${icon('check', 'tick')}<span>${esc(a.title || (a.lang ? langName(a.lang) : 'Track ' + (a.index + 1)))}</span><small>${esc((a.codec || '').toUpperCase())} ${chLabel(a.channels)}</small></button>`).join('') : '<div class="p-opt">Default</div>'}
      </div><div><h5>Subtitles</h5>
      <button class="p-opt ${!P.sub ? 'on' : ''}" data-act="sub">${icon('check', 'tick')}<span>Off</span></button>
      ${subs.map(s => `<button class="p-opt ${P.sub === s.key ? 'on' : ''}" data-act="sub" data-key="${s.key}">${icon('check', 'tick')}<span>${esc(s.label)}</span><small>${esc(s.src)}</small></button>`).join('')}
      ${imageSubs ? `<div class="p-opt" style="opacity:.5;font-size:12px">${imageSubs} image-based track(s) not supported</div>` : ''}
      </div></div>`;
  } else {
    const r = P.video.playbackRate;
    html = `<div class="p-menu" data-kind="speed" style="width:220px"><h5>Playback speed</h5>${[0.5, 0.75, 1, 1.25, 1.5, 2].map(x => `<button class="p-opt ${x === r ? 'on' : ''}" data-act="rate" data-rate="${x}">${icon('check', 'tick')}<span>${x === 1 ? 'Normal' : x + '×'}</span></button>`).join('')}</div>`;
  }
  P.menus = el(html);
  $('.p-ui', P.root).appendChild(P.menus);
}

function toggleEpisodes() {
  const ex = $('.p-eps', P.root);
  if (ex) { ex.remove(); P.menus = null; return; }
  const show = showOf(P.item);
  const eps = show.episodes.filter(e => e.season === P.item.season);
  const panel = el(`<div class="p-eps"><h3>${esc(titleOf(show))} · Season ${P.item.season}</h3>${eps.map(e => `
    <div class="ep ${e.id === P.item.id ? 'current' : ''}" data-act="ep" data-id="${e.id}">
      <div class="ep-still">${stillUrl(e) ? `<img src="${stillUrl(e)}">` : ''}${progFrac(e.id) ? `<div class="prog"><i style="width:${progFrac(e.id) * 100}%"></i></div>` : ''}</div>
      <div class="ep-body"><h4>${e.episode}. ${esc(epTitle(e))} ${isWatched(e.id) ? icon('check', 'ep-check') : ''}</h4><p>${esc((epMeta(e) || {}).overview || '')}</p></div>
    </div>`).join('')}</div>`);
  P.menus = panel;
  $('.p-ui', P.root).appendChild(panel);
  setTimeout(() => panel.querySelector('.current')?.scrollIntoView({ block: 'center' }), 50);
}

// ---------- subtitles ----------
async function selectSub(key) {
  P.sub = key;
  P.cues = [];
  P.cueIdx = 0;
  $('.subs-layer', P.root).innerHTML = '';
  applySubStyle();
  if (!key) return;
  const token = (P.subToken = Symbol());
  try {
    const res = await fetch(mediaUrl('sub', { id: P.item.id, key }));
    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = '';
    for (;;) {
      const { value, done } = await reader.read();
      if (!P || P.subToken !== token) { reader.cancel(); return; }
      if (value) buf += dec.decode(value, { stream: true });
      const cut = done ? buf.length : buf.lastIndexOf('\n\n');
      if (cut > 0) { P.cues.push(...parseVtt(buf.slice(0, cut))); buf = buf.slice(cut); P.cues.sort((a, b) => a.s - b.s); }
      if (done) break;
    }
    if (!P.cues.length) toast('Subtitle track is empty', 'subs');
  } catch { toast('Could not load subtitles', 'subs'); }
}

function parseVtt(txt) {
  const out = [];
  const t2s = (t) => { const p = t.trim().split(':').map(parseFloat); return p.length === 3 ? p[0] * 3600 + p[1] * 60 + p[2] : p[0] * 60 + p[1]; };
  for (const block of txt.replace(/\r/g, '').split(/\n\n+/)) {
    const lines = block.split('\n');
    const i = lines.findIndex(l => l.includes('-->'));
    if (i < 0) continue;
    const [a, b] = lines[i].split('-->');
    const text = lines.slice(i + 1).join('\n').replace(/\{\\[^}]*\}/g, '').replace(/\\N/g, '\n').trim();
    if (!text) continue;
    out.push({ s: t2s(a), e: t2s(b.trim().split(/\s/)[0]), text });
  }
  return out;
}

const safeCue = (t) => esc(t).replace(/&lt;(\/?)(i|b|u)&gt;/g, '<$1$2>').replace(/&lt;[^&]*&gt;/g, '');

function renderSubs(t) {
  if (!P.sub || !P.cues.length) return;
  const active = [];
  for (const c of P.cues) { if (c.s > t) break; if (c.e >= t) active.push(c); }
  const html = active.map(c => `<span class="cue">${safeCue(c.text)}</span>`).join('<br>');
  const layer = $('.subs-layer', P.root);
  if (layer.dataset.html !== html) { layer.innerHTML = html; layer.dataset.html = html; }
}

export function applySubStyle(layer) {
  const st = S.settings.subtitleStyle || {};
  const l = layer || (P && $('.subs-layer', P.root));
  if (!l) return;
  l.className = 'subs-layer ' + (st.background || 'shadow') + (st.font === 'serif' ? ' serif' : '');
  l.style.setProperty('--sub-scale', (st.size || 100) / 100);
  l.style.setProperty('--sub-color', st.color || '#fff');
}

function onVideoError() {
  if (!P || !P.plan) return;
  const t = now();
  if (P.mode === 'stream' && P.caps.hevc && P.plan.video && P.plan.video.codec === 'hevc') {
    P.caps.hevc = false; S.caps.hevc = false;
    toast('HEVC not supported here — transcoding', 'film');
    window.ag.plan(P.item.id, P.caps).then(pl => { P.plan = pl; load(t); });
    return;
  }
  if (P.mode === 'direct' && !P.forceStream) { P.forceStream = true; load(t); return; }
  showError('Playback failed', 'This file could not be decoded. It may be damaged or use an unsupported codec.');
}

function showError(title, msg) {
  if (!P) return;
  $('.p-center', P.root).innerHTML = '';
  P.root.appendChild(el(`<div class="p-error"><div><div class="big">${icon('film')}</div><h2>${esc(title)}</h2><p>${esc(msg)}</p><button class="btn btn-neon" data-act="close">${icon('back')} Go back</button></div></div>`));
}

function onKey(e) {
  if (!P) return false;
  if (document.querySelector('.modal-wrap')) return false;
  const k = e.key;
  wake();
  if ((k === 'ArrowUp' || k === 'ArrowDown' || k === 'Enter') && P.menus) return false; // let spatial nav drive menus
  switch (k) {
    case ' ': case 'k': case 'K': act('toggle'); return true;
    case 'ArrowLeft': case 'j': case 'J': act('rew'); return true;
    case 'ArrowRight': case 'l': case 'L': act('fwd'); return true;
    case 'ArrowUp': setVolume(P.video.volume + 0.05); return true;
    case 'ArrowDown': setVolume(P.video.volume - 0.05); return true;
    case 'f': case 'F': act('fs'); return true;
    case 'm': case 'M': act('mute'); return true;
    case 'n': case 'N': if (upNext()) act('next'); return true;
    case 's': case 'S': {
      const list = [null, ...subtitleList().map(s => s.key)];
      const i = list.indexOf(P.sub);
      const nk = list[(i + 1) % list.length];
      selectSub(nk);
      toast('Subtitles: ' + (nk ? subtitleList().find(s => s.key === nk).label : 'Off'), 'subs');
      return true;
    }
    case 'Escape': case 'Backspace':
      if (P.menus) { closeMenus(); return true; }
      closePlayer();
      return true;
  }
  return false;
}

export async function closePlayer(silent = false) {
  if (!P || P.closing) return;
  P.closing = true;
  const s = P;
  persist();
  if (s.playedSecs > 1) tick(s.item.id, s.item.type === 'musicvideo' ? 'music' : 'video', Math.round(s.playedSecs));
  clearInterval(s.nextTimer); clearTimeout(s.saveTimer); clearTimeout(s.idleTimer); clearTimeout(s.seekTimer);
  s.unkeys && s.unkeys();
  s.offFs && s.offFs();
  s.video.pause();
  s.video.removeAttribute('src');
  s.video.load();
  P = null;
  window.ag.win.keepAwake(false);
  window.ag.win.fullscreen(false);
  if (!silent) {
    s.root.style.transition = 'opacity .35s';
    s.root.style.opacity = '0';
    await new Promise(r => setTimeout(r, 340));
  }
  s.root.classList.add('hidden');
  s.root.style.opacity = '';
  s.root.innerHTML = '';
  emit('user');
}
