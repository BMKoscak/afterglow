// Afterglow — Electron main process.
const { app, BrowserWindow, ipcMain, dialog, shell, nativeTheme, powerSaveBlocker } = require('electron');
const path = require('path');
const fs = require('fs');
const { createStore } = require('./store');
const { scanLibrary, detectFolders } = require('./scanner');
const { Tmdb, enrichLibrary } = require('./tmdb');
const { createServer } = require('./server');

app.setName('Afterglow');
if (process.env.AG_USER_DATA) app.setPath('userData', process.env.AG_USER_DATA);
nativeTheme.themeSource = 'dark';
app.commandLine.appendSwitch('enable-features', 'PlatformHEVCDecoderSupport');
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');

let win = null;
let store, server, port, tmdb;
let index = new Map();
let scanning = false;
let enriching = false;
let blocker = null;

function rebuildIndex() {
  index = new Map();
  const lib = store.library.data;
  for (const m of lib.movies) index.set(m.id, m);
  for (const s of lib.shows) { index.set(s.id, s); for (const e of s.episodes) index.set(e.id, e); }
  for (const t of lib.tracks) index.set(t.id, t);
  for (const v of lib.musicVideos) index.set(v.id, v);
}

function send(channel, payload) {
  if (win && !win.isDestroyed()) win.webContents.send(channel, payload);
}

async function runScan() {
  if (scanning) return { busy: true };
  const s = store.settings.data;
  const folders = s.folders || {};
  if (![...(folders.movies || []), ...(folders.tv || []), ...(folders.music || [])].length) return { error: 'No folders configured' };
  const missing = [...folders.movies, ...folders.tv, ...folders.music].filter(f => !fs.existsSync(f));
  if (missing.length && missing.length === [...folders.movies, ...folders.tv, ...folders.music].length) return { error: 'offline' };
  scanning = true;
  send('scan:progress', { phase: 'start', count: 0 });
  try {
    const live = {
      movies: folders.movies.filter(f => fs.existsSync(f)),
      tv: folders.tv.filter(f => fs.existsSync(f)),
      music: folders.music.filter(f => fs.existsSync(f))
    };
    const result = await scanLibrary(live, {
      coverDir: path.join(store.dir, 'covers'),
      previous: store.library.data,
      onProgress: (p) => send('scan:progress', p)
    });
    store.library.data = result;
    store.library.save(true);
    rebuildIndex();
    send('library:updated', libraryPayload());
    send('scan:progress', { phase: 'done', count: result.movies.length + result.shows.length + result.tracks.length });
    runEnrich();
    return { ok: true };
  } catch (e) {
    send('scan:progress', { phase: 'error', message: e.message });
    return { error: e.message };
  } finally {
    scanning = false;
  }
}

async function runEnrich(force = false) {
  if (enriching || !store.settings.data.tmdbKey) return;
  enriching = true;
  let lastPush = 0;
  try {
    await enrichLibrary(tmdb, store.library.data, store.meta.data, {
      force,
      onProgress: (p) => {
        send('meta:progress', p);
        store.meta.save();
        if (Date.now() - lastPush > 2500 || p.done === p.total) { lastPush = Date.now(); send('meta:updated', store.meta.data); }
      }
    });
  } catch (e) {
    send('meta:progress', { error: e.message });
  } finally {
    enriching = false;
    store.meta.save(true);
    send('meta:updated', store.meta.data);
  }
}

function libraryPayload() {
  const l = store.library.data;
  return { movies: l.movies, shows: l.shows, tracks: l.tracks, musicVideos: l.musicVideos, scannedAt: l.scannedAt };
}

function rootOnline() {
  const f = store.settings.data.folders || {};
  const all = [...(f.movies || []), ...(f.tv || []), ...(f.music || [])];
  return all.length ? all.some(p => fs.existsSync(p)) : false;
}

function registerIpc() {
  ipcMain.handle('app:info', () => ({ port, token: server.token, platform: process.platform, version: app.getVersion(), online: rootOnline() }));
  ipcMain.handle('settings:get', () => store.settings.data);
  ipcMain.handle('settings:set', (_e, patch) => {
    Object.assign(store.settings.data, patch);
    store.settings.save();
    if (patch.tmdbKey !== undefined || patch.tmdbLanguage !== undefined) runEnrich();
    return store.settings.data;
  });
  ipcMain.handle('dialog:folder', async (_e, title) => {
    const r = await dialog.showOpenDialog(win, { title: title || 'Choose folder', properties: ['openDirectory'] });
    return r.canceled ? null : r.filePaths[0];
  });
  ipcMain.handle('library:detect', (_e, root) => detectFolders(root));
  ipcMain.handle('library:get', () => libraryPayload());
  ipcMain.handle('library:scan', () => runScan());
  ipcMain.handle('library:online', () => rootOnline());
  ipcMain.handle('meta:get', () => store.meta.data);
  ipcMain.handle('meta:refresh', () => runEnrich(true));
  ipcMain.handle('tmdb:test', async (_e, key) => {
    const t = new Tmdb(() => key, () => 'en-US');
    try { await t.test(); return { ok: true }; } catch (e) { return { ok: false, error: e.message }; }
  });
  ipcMain.handle('tmdb:search', async (_e, { kind, query, year }) => {
    try { return await tmdb.search(kind, query, year); } catch (e) { return { error: e.message }; }
  });
  ipcMain.handle('tmdb:match', async (_e, { itemId, tmdbId }) => {
    const item = index.get(itemId);
    if (!item) return { error: 'not found' };
    store.meta.data.overrides[itemId] = tmdbId;
    try {
      if (item.type === 'movie') store.meta.data.movies[itemId] = await tmdb.movie(tmdbId);
      else store.meta.data.shows[itemId] = await tmdb.tv(tmdbId, item.seasons);
      store.meta.save(true);
      send('meta:updated', store.meta.data);
      return { ok: true };
    } catch (e) { return { error: e.message }; }
  });

  ipcMain.handle('profiles:list', () => store.profiles.data.list);
  ipcMain.handle('profiles:create', (_e, p) => store.createProfile(p));
  ipcMain.handle('profiles:update', (_e, { id, patch }) => {
    const p = store.profiles.data.list.find(x => x.id === id);
    if (p) { Object.assign(p, patch); store.profiles.save(); }
    return p;
  });
  ipcMain.handle('profiles:delete', (_e, id) => {
    store.profiles.data.list = store.profiles.data.list.filter(x => x.id !== id);
    store.profiles.save();
    try { fs.unlinkSync(path.join(store.dir, 'users', id + '.json')); } catch { /* none */ }
    return true;
  });
  ipcMain.handle('user:get', (_e, id) => store.user(id).data);
  ipcMain.handle('user:patch', (_e, { id, patch }) => {
    const u = store.user(id);
    Object.assign(u.data, patch);
    u.save();
    return true;
  });
  ipcMain.handle('user:progress', (_e, { id, itemId, pos, dur, watched }) => {
    const u = store.user(id);
    const prev = u.data.progress[itemId] || {};
    u.data.progress[itemId] = { pos, dur, updated: Date.now(), watched: watched !== undefined ? watched : (prev.watched || (dur > 0 && pos / dur > 0.92)) };
    u.save();
    return u.data.progress[itemId];
  });
  ipcMain.handle('user:tick', (_e, { id, itemId, kind, secs }) => {
    const u = store.user(id);
    const day = new Date().toISOString().slice(0, 10);
    const d = u.data.daily[day] || (u.data.daily[day] = { video: 0, music: 0 });
    d[kind === 'music' ? 'music' : 'video'] += secs;
    u.data.itemSecs[itemId] = (u.data.itemSecs[itemId] || 0) + secs;
    u.save();
    return true;
  });
  ipcMain.handle('user:play', (_e, { id, trackId }) => {
    const u = store.user(id);
    u.data.plays[trackId] = (u.data.plays[trackId] || 0) + 1;
    u.data.recentMusic = [trackId, ...u.data.recentMusic.filter(x => x !== trackId)].slice(0, 60);
    u.save();
    return true;
  });

  ipcMain.handle('play:plan', async (_e, { itemId, caps }) => {
    const item = index.get(itemId);
    if (!item) return { error: 'Item not found' };
    try { return await server.planPlayback(item, caps); } catch (e) { return { error: e.code === 'OFFLINE' ? 'offline' : e.message }; }
  });

  ipcMain.handle('win:fullscreen', (_e, on) => { if (win) win.setFullScreen(on === undefined ? !win.isFullScreen() : !!on); return win && win.isFullScreen(); });
  ipcMain.handle('win:keepAwake', (_e, on) => {
    if (on && blocker === null) blocker = powerSaveBlocker.start('prevent-display-sleep');
    if (!on && blocker !== null) { powerSaveBlocker.stop(blocker); blocker = null; }
    return true;
  });
  ipcMain.handle('shell:reveal', (_e, itemId) => { const it = index.get(itemId); if (it) shell.showItemInFolder(it.file); });
  ipcMain.handle('shell:open', (_e, url) => { if (/^https:\/\//.test(url)) shell.openExternal(url); });
}

async function createWindow() {
  win = new BrowserWindow({
    width: 1440, height: 900, minWidth: 980, minHeight: 620,
    backgroundColor: '#07060b', show: false,
    title: 'Afterglow',
    icon: path.join(__dirname, '..', '..', 'build', 'icon.png'),
    titleBarStyle: process.platform === 'darwin' ? 'hiddenInset' : 'hidden',
    titleBarOverlay: process.platform === 'win32' ? { color: '#00000000', symbolColor: '#e8e6f0', height: 38 } : undefined,
    trafficLightPosition: { x: 16, y: 14 },
    webPreferences: { preload: path.join(__dirname, '..', 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false }
  });
  win.once('ready-to-show', () => win.show());
  win.on('enter-full-screen', () => send('win:fullscreen', true));
  win.on('leave-full-screen', () => send('win:fullscreen', false));
  // keep navigation inside the app; open other links in the browser
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https:\/\//.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith(`http://127.0.0.1:${port}`)) e.preventDefault(); });
  await win.loadURL(`http://127.0.0.1:${port}/`);
}

app.whenReady().then(async () => {
  store = createStore(path.join(app.getPath('userData'), 'data'));
  tmdb = new Tmdb(() => store.settings.data.tmdbKey, () => store.settings.data.tmdbLanguage || 'en-US');
  rebuildIndex();
  server = createServer({
    rendererDir: path.normalize(path.join(__dirname, '..', 'renderer')),
    cacheDir: path.join(app.getPath('userData'), 'cache'),
    coverDir: path.join(store.dir, 'covers'),
    getItem: (id) => index.get(id)
  });
  port = await server.ready;
  registerIpc();
  await createWindow();
  // rescan quietly on launch when the disk is plugged in
  if (store.settings.data.onboarded && rootOnline()) setTimeout(runScan, 2500);
  // detect the disk being plugged in / removed
  let lastOnline = rootOnline();
  setInterval(() => {
    const now = rootOnline();
    if (now !== lastOnline) { lastOnline = now; send('library:online', now); if (now) runScan(); }
  }, 5000);
});

app.on('window-all-closed', () => { if (server) server.shutdown(); app.quit(); });
