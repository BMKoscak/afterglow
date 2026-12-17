// Music engine: queue, shuffle/repeat, mini player, Now Playing with audio-reactive visualizer, media keys.
import { S, mediaUrl, byId, albumIdOf, isLiked, toggleLike, tick, emit } from './state.js';
import { $, esc, icon, el, fmtTime, toast, shuffle as shuf } from './util.js';
import { pushKeys } from './nav.js';

const M = {
  audio: new Audio(), queue: [], order: [], pos: -1, shuffle: false, repeat: 'off', offset: 0, mode: 'direct', plan: null,
  ctx: null, analyser: null, freq: null, wave: null, lastT: 0, played: 0, counted: false, vizMode: localStorage.getItem('ag.viz') || 'orbit', raf: 0
};
M.audio.preload = 'auto';
M.audio.volume = +(localStorage.getItem('ag.mvol') || 0.9);

export const currentTrack = () => (M.pos >= 0 ? M.queue[M.order[M.pos]] : null);
export const isMusicPlaying = () => !M.audio.paused && !!currentTrack();
export function pauseMusic() { if (!M.audio.paused) M.audio.pause(); }

export async function playTracks(list, start = 0, opts = {}) {
  if (!list.length) return;
  M.queue = [...list];
  M.shuffle = opts.shuffle ?? M.shuffle;
  M.order = list.map((_, i) => i);
  if (M.shuffle) {
    const rest = shuf(M.order.filter(i => i !== start));
    M.order = opts.shuffle && opts.random ? shuf(M.order) : [start, ...rest];
    M.pos = 0;
  } else M.pos = start;
  await loadCurrent(true);
}

export function enqueue(tracks, next = false) {
  if (!currentTrack()) return playTracks(tracks, 0);
  const base = M.queue.length;
  M.queue.push(...tracks);
  const idxs = tracks.map((_, i) => base + i);
  if (next) M.order.splice(M.pos + 1, 0, ...idxs); else M.order.push(...idxs);
  toast(next ? `Playing next: ${tracks.length > 1 ? tracks.length + ' songs' : tracks[0].title}` : `Added to queue`, 'queue');
  renderMini();
}

async function loadCurrent(autoplay) {
  const t = currentTrack();
  if (!t) return;
  M.counted = false;
  M.played = 0;
  M.lastT = 0;
  const plan = await window.ag.plan(t.id, S.caps);
  if (plan.error) { toast(plan.error === 'offline' ? 'Media disk not connected' : 'Can\'t play ' + t.title, 'music'); return; }
  M.plan = plan;
  M.mode = plan.mode;
  M.offset = 0;
  M.audio.src = plan.mode === 'direct' ? mediaUrl('media', { id: t.id }) : mediaUrl('stream', { id: t.id, start: 0 });
  if (autoplay) { ensureAudioGraph(); M.audio.play().catch(() => {}); }
  setMediaSession(t);
  renderMini();
  if (!$('#nowplaying').classList.contains('hidden')) renderNowPlaying(true);
  emit('music');
}

const mNow = () => M.offset + M.audio.currentTime;
const mDur = () => (currentTrack() && currentTrack().duration) || (M.plan && M.plan.duration) || (isFinite(M.audio.duration) ? M.audio.duration : 0);

function mSeek(t) {
  t = Math.max(0, Math.min(t, mDur() - 0.3));
  if (M.mode === 'direct') M.audio.currentTime = t;
  else { M.offset = t; M.audio.src = mediaUrl('stream', { id: currentTrack().id, start: t.toFixed(2) }); M.audio.play().catch(() => {}); }
}

export function togglePlay() { if (!currentTrack()) return; if (M.audio.paused) { ensureAudioGraph(); M.audio.play(); } else M.audio.pause(); }
export function next(auto = false) {
  if (M.repeat === 'one' && auto) { mSeek(0); M.audio.play(); return; }
  if (M.pos < M.order.length - 1) { M.pos++; loadCurrent(true); return; }
  if (M.repeat === 'all' || !auto) { M.pos = 0; if (M.shuffle) M.order = shuf(M.order); loadCurrent(true); return; }
  M.audio.pause();
  renderMini();
}
export function prev() {
  if (mNow() > 4 || M.pos === 0) { mSeek(0); return; }
  M.pos--;
  loadCurrent(true);
}
function toggleShuffle() {
  M.shuffle = !M.shuffle;
  const cur = M.order[M.pos];
  if (M.shuffle) { M.order = [cur, ...shuf(M.order.filter(i => i !== cur))]; M.pos = 0; }
  else { M.order = M.queue.map((_, i) => i); M.pos = cur; }
  toast(M.shuffle ? 'Shuffle on' : 'Shuffle off', 'shuffle');
  renderMini(); refreshNP();
}
function cycleRepeat() {
  M.repeat = M.repeat === 'off' ? 'all' : M.repeat === 'all' ? 'one' : 'off';
  toast({ off: 'Repeat off', all: 'Repeat all', one: 'Repeat one' }[M.repeat], 'repeat');
  renderMini(); refreshNP();
}

M.audio.addEventListener('ended', () => next(true));
M.audio.addEventListener('play', () => { renderPlayState(); emit('music'); });
M.audio.addEventListener('pause', () => { renderPlayState(); emit('music'); });
M.audio.addEventListener('timeupdate', () => {
  const t = mNow();
  const dt = t - M.lastT;
  if (dt > 0 && dt < 2.5) M.played += dt;
  M.lastT = t;
  const tr = currentTrack();
  if (tr && M.played >= 15) { tick(tr.id, 'music', Math.round(M.played)); M.played = 0; }
  if (tr && !M.counted && (t > 30 || (mDur() && t > mDur() * 0.5))) {
    M.counted = true;
    S.user.plays[tr.id] = (S.user.plays[tr.id] || 0) + 1;
    S.user.recentMusic = [tr.id, ...S.user.recentMusic.filter(x => x !== tr.id)].slice(0, 60);
    window.ag.user.play({ id: S.profile.id, trackId: tr.id });
  }
  updateProgress();
});
M.audio.addEventListener('error', () => {
  const tr = currentTrack();
  if (tr && M.mode === 'direct') { M.mode = 'stream'; M.offset = 0; M.audio.src = mediaUrl('stream', { id: tr.id, start: 0 }); M.audio.play().catch(() => {}); }
});

function setMediaSession(t) {
  if (!('mediaSession' in navigator)) return;
  navigator.mediaSession.metadata = new MediaMetadata({ title: t.title, artist: t.artist, album: t.album, artwork: t.cover ? [{ src: location.origin + '/cover/' + t.cover, sizes: '512x512' }] : [] });
  navigator.mediaSession.setActionHandler('play', () => togglePlay());
  navigator.mediaSession.setActionHandler('pause', () => togglePlay());
  navigator.mediaSession.setActionHandler('nexttrack', () => next());
  navigator.mediaSession.setActionHandler('previoustrack', () => prev());
}

function ensureAudioGraph() {
  if (M.ctx) { if (M.ctx.state === 'suspended') M.ctx.resume(); return; }
  try {
    M.ctx = new AudioContext();
    const src = M.ctx.createMediaElementSource(M.audio);
    M.analyser = M.ctx.createAnalyser();
    M.analyser.fftSize = 2048;
    M.analyser.smoothingTimeConstant = 0.82;
    src.connect(M.analyser);
    M.analyser.connect(M.ctx.destination);
    M.freq = new Uint8Array(M.analyser.frequencyBinCount);
    M.wave = new Uint8Array(M.analyser.fftSize);
  } catch (e) { console.warn('audio graph', e); }
}

// ---------------- mini player ----------------
const coverImg = (t) => (t && t.cover ? `<img src="/cover/${t.cover}">` : `<div style="width:100%;height:100%;display:grid;place-items:center;font-size:22px;color:var(--a1)">${icon('music')}</div>`);

export function renderMini() {
  const t = currentTrack();
  const mp = $('#miniplayer');
  if (!t) { mp.classList.add('hidden'); document.body.classList.remove('has-mini'); return; }
  mp.classList.remove('hidden');
  document.body.classList.add('has-mini');
  mp.innerHTML = `
    <div class="mp-prog"><i></i></div>
    <div class="mp-now" data-mact="expand"><div class="cv">${coverImg(t)}</div><div style="min-width:0"><b>${esc(t.title)}</b><span>${esc(t.artist)}</span></div></div>
    <div class="mp-ctrl">
      <button class="icon-btn ${M.shuffle ? 'on' : ''}" data-mact="shuffle" title="Shuffle">${icon('shuffle')}</button>
      <button class="icon-btn" data-mact="prev" title="Previous">${icon('prev')}</button>
      <span class="t mp-cur">0:00</span>
      <button class="icon-btn pp" data-mact="toggle">${icon(M.audio.paused ? 'play' : 'pause')}</button>
      <span class="t mp-dur">${fmtTime(mDur())}</span>
      <button class="icon-btn" data-mact="next" title="Next">${icon('next')}</button>
      <button class="icon-btn ${M.repeat !== 'off' ? 'on' : ''}" data-mact="repeat" title="Repeat: ${M.repeat}" style="position:relative">${icon('repeat')}${M.repeat === 'one' ? '<b style="position:absolute;font-size:9px;top:8px;right:8px">1</b>' : ''}</button>
    </div>
    <div class="mp-right">
      <button class="icon-btn ${isLiked(t.id) ? 'on' : ''}" data-mact="like" title="Like" style="${isLiked(t.id) ? 'color:var(--a1)' : ''}">${icon(isLiked(t.id) ? 'heart-f' : 'heart')}</button>
      <button class="icon-btn" data-mact="queue" title="Queue">${icon('queue')}</button>
      <div class="vol"><button class="icon-btn" data-mact="mute">${icon(M.audio.volume ? 'vol' : 'mute')}</button><input type="range" min="0" max="1" step="0.01" value="${M.audio.volume}" style="--v:${M.audio.volume * 100}%"></div>
      <button class="icon-btn" data-mact="expand" title="Now playing">${icon('expand')}</button>
    </div>`;
  updateProgress();
}

function renderPlayState() {
  for (const u of document.querySelectorAll('[data-mact=toggle] use')) u.setAttribute('href', M.audio.paused ? '#i-play' : '#i-pause');
  const cv = $('.np-cover');
  if (cv) cv.classList.toggle('paused', M.audio.paused);
  $('#nowplaying').classList.toggle('paused', M.audio.paused);
}

function updateProgress() {
  const t = mNow(), D = mDur();
  const p = D ? (t / D) * 100 : 0;
  const bar = $('#miniplayer .mp-prog i');
  if (bar) bar.style.width = p + '%';
  const c = $('#miniplayer .mp-cur');
  if (c) c.textContent = fmtTime(t);
  const np = $('#nowplaying');
  if (!np.classList.contains('hidden')) {
    const f = $('.np-seek .fill', np), k = $('.np-seek .knob', np);
    if (f && !np.dragging) { f.style.width = p + '%'; k.style.left = p + '%'; }
    const a = $('.np-cur', np); if (a) a.textContent = fmtTime(t);
    const d = $('.np-dur', np); if (d) d.textContent = fmtTime(D);
  }
}

function musicAct(a, btn, e) {
  const t = currentTrack();
  switch (a) {
    case 'toggle': return togglePlay();
    case 'next': return next();
    case 'prev': return prev();
    case 'shuffle': return toggleShuffle();
    case 'repeat': return cycleRepeat();
    case 'like': toggleLike(t.id).then(on => { toast(on ? 'Added to Liked Songs' : 'Removed from Liked Songs', 'heart'); renderMini(); refreshNP(); }); return;
    case 'mute': setMVol(M.audio.volume ? 0 : 0.9); return;
    case 'expand': return openNowPlaying();
    case 'collapse': return closeNowPlaying();
    case 'queue': if ($('#nowplaying').classList.contains('hidden')) openNowPlaying(true); else toggleQueue(); return;
    case 'viz': M.vizMode = btn.dataset.mode; localStorage.setItem('ag.viz', M.vizMode); refreshNP(); return;
    case 'qjump': M.pos = +btn.dataset.pos; loadCurrent(true); return;
  }
}

function setMVol(v) {
  M.audio.volume = Math.max(0, Math.min(1, v));
  localStorage.setItem('ag.mvol', M.audio.volume);
  for (const r of document.querySelectorAll('#miniplayer .vol input')) { r.value = M.audio.volume; r.style.setProperty('--v', M.audio.volume * 100 + '%'); }
}

document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-mact]');
  if (!b || !b.closest('#miniplayer, #nowplaying')) return;
  e.stopPropagation();
  musicAct(b.dataset.mact, b, e);
});
document.addEventListener('input', (e) => { if (e.target.matches('#miniplayer .vol input')) setMVol(+e.target.value); });
document.addEventListener('pointerdown', (e) => {
  const bar = e.target.closest('#miniplayer .mp-prog');
  if (bar) { const r = bar.getBoundingClientRect(); mSeek((e.clientX - r.left) / r.width * mDur()); }
});

// ---------------- now playing ----------------
let unkeys = null;
export function openNowPlaying(withQueue = false) {
  if (!currentTrack()) return;
  const np = $('#nowplaying');
  np.classList.remove('hidden', 'closing');
  renderNowPlaying();
  if (withQueue) toggleQueue();
  unkeys = pushKeys((e) => {
    if (np.classList.contains('hidden')) return false;
    if (e.key === 'Escape' || e.key === 'Backspace') { if ($('.np-queue', np)) { toggleQueue(); return true; } closeNowPlaying(); return true; }
    if (e.key === ' ' || e.key === 'k') { togglePlay(); return true; }
    if (e.key === 'l') { mSeek(mNow() + 10); return true; }
    if (e.key === 'j') { mSeek(mNow() - 10); return true; }
    return false;
  });
  startViz();
}

export function closeNowPlaying() {
  const np = $('#nowplaying');
  np.classList.add('closing');
  cancelAnimationFrame(M.raf);
  unkeys && unkeys();
  setTimeout(() => { np.classList.add('hidden'); np.innerHTML = ''; }, 380);
}

function refreshNP() { if (!$('#nowplaying').classList.contains('hidden')) renderNowPlaying(true); }

const VIZ = [['orbit', 'Spectrum'], ['bars', 'Bars'], ['wave', 'Wave'], ['off', 'Off']];
const ARM = `<svg viewBox="0 0 400 300" aria-hidden="true"><circle cx="360" cy="40" r="30" fill="#232220"/><circle cx="360" cy="40" r="10" fill="#3A3835"/><path d="M360 40 L176 222 L124 258" stroke="#CFCBC4" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="100" y="246" width="40" height="24" rx="4" fill="#F2F0EC" transform="rotate(-35 120 258)"/><rect x="368" y="74" width="10" height="44" rx="3" fill="#3A3835" transform="rotate(-45 373 96)"/></svg>`;

function renderNowPlaying(keepCanvas = false) {
  const t = currentTrack();
  const np = $('#nowplaying');
  const hadQueue = !!$('.np-queue', np);
  const canvas = keepCanvas ? $('#np-canvas', np) : null;
  if (M.vizMode === 'vinyl') M.vizMode = 'orbit';
  const nx = M.order[M.pos + 1] != null ? M.queue[M.order[M.pos + 1]] : null;
  const trk = t.track ? `Track ${t.track}` : '';
  const fmt = (t.codec || '').replace(/MPEG 1 Layer 3/i, 'MP3').toUpperCase();
  np.classList.toggle('paused', M.audio.paused);
  np.innerHTML = `
    <div class="np-record"><div class="np-cover ${M.audio.paused ? 'paused' : ''}"><div class="np-label">${coverImg(t)}</div></div></div>
    <div class="np-arm">${ARM}</div>
    <div class="np-top">
      <span class="brand-word np-word">afterglow<i>.</i></span>
      <span class="np-lbl">Now playing</span>
      <div class="mode">${VIZ.map(([m, l]) => `<button class="${M.vizMode === m ? 'on' : ''}" data-mact="viz" data-mode="${m}">${l}</button>`).join('')}</div>
      <button class="icon-btn" data-mact="queue" title="Queue">${icon('queue')}</button>
      <button class="icon-btn" data-mact="collapse" title="Close">${icon('chev-d')}</button>
    </div>
    <div class="np-left">
      <div class="np-album"><div class="cv">${coverImg(t)}</div><div><b>${esc(t.album || 'Single')}</b><span>${[t.year, trk].filter(Boolean).join(' · ')}</span></div></div>
      <div class="np-meta"><h1>${esc(t.title)}</h1><p>${esc(t.artist)}</p></div>
      <div class="np-time"><span class="np-cur">0:00</span><span class="np-dur">/ ${fmtTime(mDur())}</span>${fmt ? `<span class="tag">${esc(fmt)}</span>` : ''}</div>
      <div class="np-seek"><div class="seek"><div class="rail"><div class="fill"></div><div class="knob"></div></div></div></div>
      <div class="np-ctrl">
        <button class="icon-btn ${M.shuffle ? 'on' : ''}" data-mact="shuffle" title="Shuffle">${icon('shuffle')}</button>
        <button class="icon-btn" data-mact="prev" title="Previous">${icon('prev')}</button>
        <button class="icon-btn pp" data-mact="toggle">${icon(M.audio.paused ? 'play' : 'pause')}</button>
        <button class="icon-btn" data-mact="next" title="Next">${icon('next')}</button>
        <button class="icon-btn ${M.repeat !== 'off' ? 'on' : ''}" data-mact="repeat" title="Repeat: ${M.repeat}">${icon('repeat')}</button>
        <button class="icon-btn ${isLiked(t.id) ? 'on' : ''}" data-mact="like" title="Like">${icon(isLiked(t.id) ? 'heart-f' : 'heart')}</button>
        ${nx ? `<span class="np-next">Next — <b>${esc(nx.title)}</b> · ${fmtTime(nx.duration || 0)}</span>` : ''}
      </div>
    </div>`;
  const cv = canvas || document.createElement('canvas');
  cv.id = 'np-canvas';
  np.insertBefore(cv, np.firstChild);
  if (hadQueue) toggleQueue();
  const seek = $('.np-seek .seek', np);
  seek.addEventListener('pointerdown', (e) => { np.dragging = true; seek.setPointerCapture(e.pointerId); seek.classList.add('drag'); });
  seek.addEventListener('pointermove', (e) => { if (!np.dragging) return; const r = $('.rail', seek).getBoundingClientRect(); const p = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); $('.fill', seek).style.width = p * 100 + '%'; $('.knob', seek).style.left = p * 100 + '%'; });
  seek.addEventListener('pointerup', (e) => { if (!np.dragging) return; np.dragging = false; seek.classList.remove('drag'); const r = $('.rail', seek).getBoundingClientRect(); mSeek(Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)) * mDur()); });
  updateProgress();
}

function toggleQueue() {
  const np = $('#nowplaying');
  const ex = $('.np-queue', np);
  if (ex) { ex.remove(); return; }
  const upcoming = M.order.slice(M.pos).map((qi, k) => ({ t: M.queue[qi], pos: M.pos + k }));
  const q = el(`<div class="np-queue"><h3>${icon('queue')} Queue <small style="color:var(--dim);font-weight:400;font-size:13px;margin-left:auto">${upcoming.length} songs</small></h3>
    ${upcoming.slice(0, 200).map(({ t, pos }, k) => `<div class="trk ${k === 0 ? 'playing' : ''}" data-mact="qjump" data-pos="${pos}">
      <div class="t">${t.cover ? `<img src="/cover/${t.cover}">` : '<div class="mini-ph"></div>'}<div><b>${k === 0 ? '<span class="eq"><i></i><i></i><i></i></span> ' : ''}${esc(t.title)}</b><span>${esc(t.artist)}</span></div></div>
      <span class="d">${fmtTime(t.duration)}</span></div>`).join('')}</div>`);
  np.appendChild(q);
}

// ---------------- visualizer ----------------
// Flat and quiet: ticks around the record's rim, or a thin band along the bottom.
function startViz() {
  cancelAnimationFrame(M.raf);
  let rot = 0;
  const draw = () => {
    const np = $('#nowplaying');
    const cv = $('#np-canvas', np);
    if (!cv || np.classList.contains('hidden')) return;
    const dpr = Math.min(2, devicePixelRatio || 1);
    const W = cv.clientWidth, H = cv.clientHeight;
    if (cv.width !== W * dpr) { cv.width = W * dpr; cv.height = H * dpr; }
    const g = cv.getContext('2d');
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, W, H);
    const a1 = getComputedStyle(document.body).getPropertyValue('--a1').trim() || '#FF6A3D';
    const fg = '#F2F0EC';
    let freq = M.freq, wave = M.wave;
    if (M.analyser && !M.audio.paused) { M.analyser.getByteFrequencyData(freq); M.analyser.getByteTimeDomainData(wave); }
    else if (freq) { for (let i = 0; i < freq.length; i++) freq[i] *= 0.9; if (wave) wave.fill(128); }
    if (!freq) { freq = new Uint8Array(1024); wave = new Uint8Array(2048).fill(128); }
    if (M.vizMode !== 'off') {
      const rec = $('.np-record', np);
      const r = rec ? rec.getBoundingClientRect() : { left: W, top: H / 2, width: 0 };
      const cx = r.left + r.width / 2, cy = r.top + r.width / 2, R = r.width / 2 + 16;
      rot += M.audio.paused ? 0 : 0.0012;
      if (M.vizMode === 'orbit') {
        const N = 180;
        g.lineCap = 'butt';
        for (let i = 0; i < N; i++) {
          const ang = (i / N) * Math.PI * 2 + rot;
          const x1 = cx + Math.cos(ang) * R, y1 = cy + Math.sin(ang) * R;
          if (x1 > W + 4 || y1 < -60 || y1 > H + 60) continue;
          const bin = Math.floor(Math.pow(((i * 7) % N) / N, 1.5) * 380) + 2;
          const v = freq[bin] / 255;
          const len = 3 + v * v * 90;
          g.strokeStyle = v > 0.72 ? a1 : fg;
          g.globalAlpha = v > 0.72 ? 1 : 0.18 + v * 0.55;
          g.lineWidth = 2;
          g.beginPath(); g.moveTo(x1, y1); g.lineTo(cx + Math.cos(ang) * (R + len), cy + Math.sin(ang) * (R + len)); g.stroke();
        }
      } else if (M.vizMode === 'bars') {
        const N = 120, base = H - 1, bw = W / N;
        for (let i = 0; i < N; i++) {
          const bin = Math.floor(Math.pow(i / N, 1.7) * 500) + 2;
          const v = freq[bin] / 255;
          const h = 2 + v * v * H * 0.16;
          g.fillStyle = v > 0.7 ? a1 : fg;
          g.globalAlpha = v > 0.7 ? 1 : 0.22 + v * 0.4;
          g.fillRect(i * bw + 1, base - h, bw - 2, h);
        }
      } else if (M.vizMode === 'wave') {
        const mid = H - 70;
        g.lineWidth = 2; g.strokeStyle = a1; g.globalAlpha = 1;
        g.beginPath();
        const step = wave.length / W;
        for (let x = 0; x < W; x += 3) {
          const v = (wave[Math.floor(x * step)] - 128) / 128;
          const y = mid + v * 48;
          x ? g.lineTo(x, y) : g.moveTo(x, y);
        }
        g.stroke();
      }
    }
    g.globalAlpha = 1;
    M.raf = requestAnimationFrame(draw);
  };
  M.raf = requestAnimationFrame(draw);
}

// global media keys while browsing (not in video player / inputs)
pushKeys((e) => {
  if (!currentTrack()) return false;
  if (!document.querySelector('#player').classList.contains('hidden')) return false;
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement && document.activeElement.tagName)) return false;
  if (e.key === 'MediaPlayPause') { togglePlay(); return true; }
  if (e.key === 'MediaTrackNext') { next(); return true; }
  if (e.key === 'MediaTrackPrevious') { prev(); return true; }
  if (e.key === ' ' && $('#nowplaying').classList.contains('hidden') && !document.querySelector('.modal-wrap') && $('#search').classList.contains('hidden')) { togglePlay(); return true; }
  return false;
});

export { byId, albumIdOf };
