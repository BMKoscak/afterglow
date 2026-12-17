const { contextBridge, ipcRenderer } = require('electron');

const invoke = (ch, arg) => ipcRenderer.invoke(ch, arg);
const on = (ch, cb) => { const h = (_e, d) => cb(d); ipcRenderer.on(ch, h); return () => ipcRenderer.removeListener(ch, h); };

contextBridge.exposeInMainWorld('ag', {
  info: () => invoke('app:info'),
  settings: { get: () => invoke('settings:get'), set: (p) => invoke('settings:set', p) },
  pickFolder: (title) => invoke('dialog:folder', title),
  library: {
    get: () => invoke('library:get'), scan: () => invoke('library:scan'), detect: (root) => invoke('library:detect', root), online: () => invoke('library:online'),
    onProgress: (cb) => on('scan:progress', cb), onUpdated: (cb) => on('library:updated', cb), onOnline: (cb) => on('library:online', cb)
  },
  meta: {
    get: () => invoke('meta:get'), refresh: () => invoke('meta:refresh'),
    onUpdated: (cb) => on('meta:updated', cb), onProgress: (cb) => on('meta:progress', cb)
  },
  tmdb: { test: (key) => invoke('tmdb:test', key), search: (a) => invoke('tmdb:search', a), match: (a) => invoke('tmdb:match', a) },
  profiles: {
    list: () => invoke('profiles:list'), create: (p) => invoke('profiles:create', p),
    update: (id, patch) => invoke('profiles:update', { id, patch }), remove: (id) => invoke('profiles:delete', id)
  },
  user: {
    get: (id) => invoke('user:get', id), patch: (id, patch) => invoke('user:patch', { id, patch }),
    progress: (a) => invoke('user:progress', a), tick: (a) => invoke('user:tick', a), play: (a) => invoke('user:play', a)
  },
  plan: (itemId, caps) => invoke('play:plan', { itemId, caps }),
  win: { fullscreen: (on) => invoke('win:fullscreen', on), keepAwake: (on) => invoke('win:keepAwake', on), onFullscreen: (cb) => on('win:fullscreen', cb) },
  reveal: (id) => invoke('shell:reveal', id),
  openExternal: (url) => invoke('shell:open', url)
});
