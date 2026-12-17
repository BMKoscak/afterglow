// Spatial keyboard / gamepad / TV-remote navigation.
const SEL = '[data-nav], .card, .btn, .chip, .tab, .ep, .trk:not(.trk-head), .icon-btn, .prof, .p-opt, .set-nav button, .toggle, .swatch, .match-item, input:not([type=range]), select, .hero-dots button';
let current = null;
const handlers = []; // custom key handlers, last registered wins first

export function pushKeys(fn) { handlers.push(fn); return () => { const i = handlers.indexOf(fn); if (i >= 0) handlers.splice(i, 1); }; }

function scope() {
  const order = ['.modal-wrap', '#player:not(.hidden)', '#nowplaying:not(.hidden)', '#search:not(.hidden)'];
  for (const s of order) { const all = document.querySelectorAll(s); if (all.length) return all[all.length - 1]; }
  return document.body;
}

function visible(e) {
  if (e.closest('.hidden')) return false;
  const r = e.getBoundingClientRect();
  return r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && r.right > -innerWidth && r.left < innerWidth * 2;
}

function candidates() {
  const root = scope();
  return [...root.querySelectorAll(SEL)].filter(e => {
    if (!visible(e)) return false;
    if (root === document.body && e.closest('#player, #nowplaying, #search, #modal-root')) return false;
    if (e.closest('.card') && e !== e.closest('.card')) return false; // card children are not separate stops
    return true;
  });
}

export function setFocus(e, scroll = true) {
  if (current) current.classList.remove('focus');
  current = e;
  if (!e) return;
  e.classList.add('focus');
  if (/^(INPUT|SELECT)$/.test(e.tagName)) e.focus({ preventScroll: true });
  else if (document.activeElement && /^(INPUT|SELECT)$/.test(document.activeElement.tagName)) document.activeElement.blur();
  if (scroll) {
    e.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'smooth' });
    const track = e.closest('.row-track');
    if (track) {
      const r = e.getBoundingClientRect(), tr = track.getBoundingClientRect();
      if (r.left < tr.left + 60) track.scrollBy({ left: r.left - tr.left - 80, behavior: 'smooth' });
      else if (r.right > tr.right - 60) track.scrollBy({ left: r.right - tr.right + 80, behavior: 'smooth' });
    }
  }
}

function move(dir) {
  const list = candidates();
  if (!list.length) return;
  if (!current || !document.contains(current) || !list.includes(current)) {
    setFocus(list.find(e => e.getBoundingClientRect().top > 60) || list[0]);
    return;
  }
  const a = current.getBoundingClientRect();
  const ac = { x: a.left + a.width / 2, y: a.top + a.height / 2 };
  let best = null, bestScore = Infinity;
  for (const e of list) {
    if (e === current) continue;
    const b = e.getBoundingClientRect();
    const bc = { x: b.left + b.width / 2, y: b.top + b.height / 2 };
    let primary, secondary;
    if (dir === 'left') { if (b.right > a.left + 4 && bc.x >= ac.x - 2) continue; primary = ac.x - bc.x; secondary = Math.abs(ac.y - bc.y); }
    if (dir === 'right') { if (b.left < a.right - 4 && bc.x <= ac.x + 2) continue; primary = bc.x - ac.x; secondary = Math.abs(ac.y - bc.y); }
    if (dir === 'up') { if (b.bottom > a.top + 4 && bc.y >= ac.y - 2) continue; primary = ac.y - bc.y; secondary = Math.abs(ac.x - bc.x); }
    if (dir === 'down') { if (b.top < a.bottom - 4 && bc.y <= ac.y + 2) continue; primary = bc.y - ac.y; secondary = Math.abs(ac.x - bc.x); }
    if (primary <= 0) continue;
    const score = primary + secondary * (dir === 'up' || dir === 'down' ? 0.6 : 3);
    if (score < bestScore) { bestScore = score; best = e; }
  }
  if (best) setFocus(best);
}

let backHandler = () => {};
export function onBack(fn) { backHandler = fn; }

document.addEventListener('keydown', (e) => {
  for (let i = handlers.length - 1; i >= 0; i--) if (handlers[i](e) === true) { e.preventDefault(); return; }
  const typing = /^(INPUT|TEXTAREA)$/.test(document.activeElement && document.activeElement.tagName) && !['ArrowUp', 'ArrowDown', 'Escape'].includes(e.key);
  if (typing) return;
  const map = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down' };
  if (map[e.key]) {
    e.preventDefault();
    document.body.classList.add('kbd');
    move(map[e.key]);
  } else if (e.key === 'Enter' && current && document.body.classList.contains('kbd') && document.contains(current)) {
    e.preventDefault();
    if (current.tagName === 'SELECT') return;
    current.click();
  } else if (e.key === 'Escape' || (e.key === 'Backspace' && !typing)) {
    e.preventDefault();
    backHandler();
  }
});
document.addEventListener('mousemove', () => { if (document.body.classList.contains('kbd')) { document.body.classList.remove('kbd'); if (current) current.classList.remove('focus'); current = null; } });

// ---------- gamepad ----------
const BTN = { 0: 'Enter', 1: 'Escape', 2: 'k', 3: '/', 4: 'j', 5: 'l', 8: 'Escape', 9: ' ', 12: 'ArrowUp', 13: 'ArrowDown', 14: 'ArrowLeft', 15: 'ArrowRight' };
const held = {};
let polling = false;
function key(k) {
  document.body.classList.add('kbd');
  document.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true }));
}
function poll(now) {
  const pads = navigator.getGamepads ? [...navigator.getGamepads()].filter(Boolean) : [];
  if (!pads.length) { polling = false; return; }
  for (const gp of pads) {
    const pressed = {};
    gp.buttons.forEach((b, i) => { if (b.pressed && BTN[i]) pressed[BTN[i]] = true; });
    const [x, y] = gp.axes;
    if (x < -0.6) pressed.ArrowLeft = true; if (x > 0.6) pressed.ArrowRight = true;
    if (y < -0.6) pressed.ArrowUp = true; if (y > 0.6) pressed.ArrowDown = true;
    for (const k of new Set([...Object.keys(pressed), ...Object.keys(held)])) {
      if (pressed[k]) {
        const h = held[k];
        const repeatable = k.startsWith('Arrow') || k === 'j' || k === 'l';
        if (!h) { held[k] = { t: now, next: now + 380 }; key(k); }
        else if (repeatable && now >= h.next) { h.next = now + 110; key(k); }
      } else delete held[k];
    }
  }
  requestAnimationFrame(poll);
}
window.addEventListener('gamepadconnected', () => { if (!polling) { polling = true; requestAnimationFrame(poll); } });
