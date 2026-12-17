// Shared helpers.
export const $ = (s, el = document) => el.querySelector(s);
export const $$ = (s, el = document) => [...el.querySelectorAll(s)];

export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const icon = (name, cls = '') => `<svg class="${cls}"><use href="#i-${name}"/></svg>`;

export function el(html) {
  const t = document.createElement('template');
  t.innerHTML = html.trim();
  return t.content.firstElementChild;
}

export function fmtTime(s) {
  if (!isFinite(s) || s < 0) s = 0;
  s = Math.floor(s);
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
  return h ? `${h}:${String(m).padStart(2, '0')}:${String(sec).padStart(2, '0')}` : `${m}:${String(sec).padStart(2, '0')}`;
}

export function fmtRuntime(min) {
  if (!min) return '';
  const h = Math.floor(min / 60), m = min % 60;
  return h ? `${h}h ${m}m` : `${m}m`;
}

export function fmtBytes(b) {
  if (!b) return '';
  const u = ['B', 'KB', 'MB', 'GB', 'TB'];
  let i = 0;
  while (b >= 1024 && i < u.length - 1) { b /= 1024; i++; }
  return b.toFixed(i > 2 ? 1 : 0) + ' ' + u[i];
}

export function hash(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}

const PH = [['#1F4A4A'], ['#3B2E52'], ['#5A2A1E'], ['#1D3B5C'], ['#2E3A22'], ['#4A3A1A'], ['#3A1F2E'], ['#16302F']];
export function phGradient(str) {
  return PH[hash(str || '') % PH.length][0];
}

export function toast(msg, ic = 'info', ms = 3200) {
  const t = el(`<div class="toast">${icon(ic)}<span>${esc(msg)}</span></div>`);
  document.getElementById('toasts').appendChild(t);
  setTimeout(() => { t.classList.add('out'); setTimeout(() => t.remove(), 400); }, ms);
}

export function debounce(fn, ms) {
  let t;
  return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

// ripple on any .btn / .icon-btn press
document.addEventListener('pointerdown', (e) => {
  const b = e.target.closest('.btn');
  if (!b) return;
  const r = b.getBoundingClientRect();
  const size = Math.max(r.width, r.height) / 2;
  const s = el(`<span class="ripple" style="width:${size}px;height:${size}px;left:${e.clientX - r.left - size / 2}px;top:${e.clientY - r.top - size / 2}px"></span>`);
  b.appendChild(s);
  setTimeout(() => s.remove(), 650);
});

// staggered entrance when a container scrolls into view
const io = new IntersectionObserver((entries) => {
  for (const en of entries) if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
}, { rootMargin: '0px 0px -40px 0px' });
export function stagger(container) {
  [...container.children].forEach((c, i) => c.style.setProperty('--i', Math.min(i, 14)));
  container.classList.add('stagger');
  io.observe(container);
}

// fade images in when loaded; swap to placeholder on error
export function wireImages(root) {
  for (const img of root.querySelectorAll('img[data-fade]')) {
    if (img.complete && img.naturalWidth) img.classList.add('loaded');
    else {
      img.addEventListener('load', () => img.classList.add('loaded'), { once: true });
      img.addEventListener('error', () => { img.style.display = 'none'; }, { once: true });
    }
  }
}

export function countUp(node, to, ms = 1400, decimals = 0) {
  const start = performance.now();
  const step = (now) => {
    const p = Math.min(1, (now - start) / ms);
    const v = to * (1 - Math.pow(1 - p, 4));
    node.textContent = v.toFixed(decimals);
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

export function shuffle(a) {
  a = [...a];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
