// Local HTTP server (127.0.0.1 only): serves the UI, media with range support,
// on-the-fly remux/transcode via ffmpeg for MKV/AVI/etc, subtitles as WebVTT and cached images.
const http = require('http');
const fs = require('fs');
const fsp = fs.promises;
const path = require('path');
const crypto = require('crypto');
const { spawn, execFile } = require('child_process');

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.json': 'application/json', '.woff2': 'font/woff2',
  '.mp4': 'video/mp4', '.m4v': 'video/mp4', '.webm': 'video/webm', '.mov': 'video/quicktime', '.mkv': 'video/x-matroska',
  '.mp3': 'audio/mpeg', '.flac': 'audio/flac', '.m4a': 'audio/mp4', '.aac': 'audio/aac', '.ogg': 'audio/ogg', '.oga': 'audio/ogg', '.opus': 'audio/ogg', '.wav': 'audio/wav'
};

const DIRECT_AUDIO_EXT = new Set(['.mp3', '.flac', '.m4a', '.aac', '.ogg', '.oga', '.opus', '.wav']);
const TEXT_SUB = new Set(['subrip', 'ass', 'ssa', 'webvtt', 'mov_text', 'text', 'srt']);

function binPath(mod) {
  // inside a packaged app the binaries live in app.asar.unpacked
  let p = mod === 'ffmpeg' ? require('ffmpeg-static') : require('ffprobe-static').path;
  return p.replace('app.asar' + path.sep, 'app.asar.unpacked' + path.sep);
}

function srtToVtt(text) {
  return 'WEBVTT\n\n' + text.replace(/\r/g, '').replace(/^﻿/, '').replace(/(\d{2}:\d{2}:\d{2}),(\d{3})/g, '$1.$2').replace(/^\d+\s*\n(?=\d{2}:\d{2})/gm, '');
}

function decodeText(buf) {
  // subtitles are often Windows-1250/1252; fall back when UTF-8 decoding shows replacement chars
  const utf = buf.toString('utf8');
  if (!utf.includes('�')) return utf;
  try { return new TextDecoder('windows-1250').decode(buf); } catch { return buf.toString('latin1'); }
}

function createServer({ rendererDir, cacheDir, coverDir, getItem }) {
  const token = crypto.randomBytes(12).toString('hex');
  const probes = new Map();
  const ffmpeg = binPath('ffmpeg');
  const ffprobe = binPath('ffprobe');
  const procs = new Set();
  fs.mkdirSync(path.join(cacheDir, 'tmdb'), { recursive: true });
  fs.mkdirSync(path.join(cacheDir, 'subs'), { recursive: true });

  function probe(file) {
    if (probes.has(file)) return probes.get(file);
    const p = new Promise((resolve, reject) => {
      execFile(ffprobe, ['-v', 'error', '-print_format', 'json', '-show_streams', '-show_format', file], { maxBuffer: 20 * 1024 * 1024 }, (err, out) => {
        if (err) return reject(err);
        try { resolve(JSON.parse(out)); } catch (e) { reject(e); }
      });
    });
    probes.set(file, p);
    p.catch(() => probes.delete(file));
    return p;
  }

  async function planPlayback(item, caps = {}) {
    const file = item.file;
    try { await fsp.access(file); } catch { const e = new Error('offline'); e.code = 'OFFLINE'; throw e; }
    const ext = path.extname(file).toLowerCase();
    if (item.type === 'track') {
      if (DIRECT_AUDIO_EXT.has(ext)) return { mode: 'direct', audioOnly: true, duration: item.duration || null, audio: [], subs: [] };
    }
    const info = await probe(file);
    const streams = info.streams || [];
    const duration = parseFloat(info.format && info.format.duration) || item.duration || null;
    const v = streams.find(s => s.codec_type === 'video' && !(s.disposition && s.disposition.attached_pic));
    const audioStreams = streams.filter(s => s.codec_type === 'audio');
    const subStreams = streams.filter(s => s.codec_type === 'subtitle');
    const tag = (s, k) => (s.tags && (s.tags[k] || s.tags[k.toUpperCase()])) || null;

    const audio = audioStreams.map((s, i) => ({
      index: i, codec: s.codec_name, channels: s.channels, lang: tag(s, 'language'), title: tag(s, 'title'),
      default: !!(s.disposition && s.disposition.default)
    }));
    const subs = subStreams.map((s, i) => ({
      key: 'emb:' + i, lang: tag(s, 'language'), label: tag(s, 'title'), codec: s.codec_name,
      forced: !!(s.disposition && s.disposition.forced), text: TEXT_SUB.has(s.codec_name), source: 'embedded'
    }));

    let videoOk = false;
    let vcopy = false;
    let hdr = false;
    if (v) {
      const prof = (v.profile || '').toLowerCase();
      const tenBitH264 = v.codec_name === 'h264' && /high 10|4:2:2|4:4:4/.test(prof);
      hdr = /smpte2084|arib-std-b67/.test(v.color_transfer || '');
      videoOk = (v.codec_name === 'h264' && !tenBitH264) || v.codec_name === 'vp9' || v.codec_name === 'vp8' ||
        (v.codec_name === 'av1' && caps.av1 !== false) || (v.codec_name === 'hevc' && caps.hevc);
      vcopy = videoOk && v.codec_name !== 'vp8';
    }
    const aOk = (a) => !a || ['aac', 'mp3', 'opus', 'vorbis', 'flac'].includes(a.codec_name);
    const directContainer = ['.mp4', '.m4v', '.webm', '.mov'].includes(ext);
    const direct = directContainer && (!v || videoOk) && aOk(audioStreams[0]) && audioStreams.length <= 1;
    return {
      mode: direct ? 'direct' : 'stream', audioOnly: !v, duration,
      video: v ? { codec: v.codec_name, width: v.width, height: v.height, hdr, transcode: !vcopy } : null,
      audio, subs
    };
  }

  function sendFile(req, res, file, type) {
    fs.stat(file, (err, st) => {
      if (err) { res.writeHead(404); return res.end(); }
      const range = req.headers.range;
      const headers = { 'Content-Type': type || MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache' };
      if (range) {
        const m = range.match(/bytes=(\d*)-(\d*)/);
        let start = m[1] ? +m[1] : 0;
        let end = m[2] ? +m[2] : st.size - 1;
        if (!m[1] && m[2]) { start = st.size - +m[2]; end = st.size - 1; }
        if (start >= st.size) { res.writeHead(416, { 'Content-Range': `bytes */${st.size}` }); return res.end(); }
        end = Math.min(end, st.size - 1);
        res.writeHead(206, { ...headers, 'Content-Range': `bytes ${start}-${end}/${st.size}`, 'Content-Length': end - start + 1 });
        fs.createReadStream(file, { start, end }).pipe(res);
      } else {
        res.writeHead(200, { ...headers, 'Content-Length': st.size });
        fs.createReadStream(file).pipe(res);
      }
    });
  }

  async function stream(req, res, q) {
    const item = getItem(q.get('id'));
    if (!item) { res.writeHead(404); return res.end(); }
    const caps = { hevc: q.get('hevc') === '1', av1: q.get('av1') !== '0' };
    let plan;
    try { plan = await planPlayback(item, caps); } catch { res.writeHead(404); return res.end(); }
    const start = Math.max(0, parseFloat(q.get('start')) || 0);
    const audioIdx = parseInt(q.get('audio') || '0', 10) || 0;
    const args = ['-hide_banner', '-loglevel', 'error', '-nostdin'];
    if (start > 0) args.push('-ss', String(start));
    args.push('-i', item.file);
    if (plan.audioOnly) {
      args.push('-map', '0:a:0', '-vn', '-c:a', 'aac', '-b:a', '256k', '-movflags', 'frag_keyframe+empty_moov+default_base_moof', '-f', 'mp4', 'pipe:1');
    } else {
      args.push('-map', '0:v:0');
      if (plan.audio.length) args.push('-map', `0:a:${Math.min(audioIdx, plan.audio.length - 1)}`);
      if (plan.video.transcode) {
        const scale = plan.video.width > 1920 ? ['-vf', 'scale=1920:-2'] : [];
        args.push(...scale, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-g', '48');
      } else {
        args.push('-c:v', 'copy');
        if (plan.video.codec === 'hevc') args.push('-tag:v', 'hvc1');
      }
      const a = plan.audio[Math.min(audioIdx, plan.audio.length - 1)];
      if (a && ['aac', 'mp3'].includes(a.codec) && (a.channels || 2) <= 2) args.push('-c:a', 'copy');
      else if (a) args.push('-c:a', 'aac', '-b:a', '224k', '-ac', '2');
      args.push('-sn', '-dn', '-avoid_negative_ts', 'make_zero', '-max_muxing_queue_size', '2048',
        '-movflags', 'frag_keyframe+empty_moov+default_base_moof', '-f', 'mp4', 'pipe:1');
    }
    const proc = spawn(ffmpeg, args, { windowsHide: true });
    procs.add(proc);
    res.writeHead(200, { 'Content-Type': plan.audioOnly ? 'audio/mp4' : 'video/mp4', 'Cache-Control': 'no-cache', 'Connection': 'close' });
    proc.stdout.pipe(res);
    let errText = '';
    proc.stderr.on('data', d => { errText += d; if (errText.length > 4000) errText = errText.slice(-4000); });
    const kill = () => { try { proc.kill('SIGKILL'); } catch { /* gone */ } };
    req.on('close', kill);
    res.on('close', kill);
    proc.on('close', (code) => { procs.delete(proc); if (code && code !== 255 && errText) console.warn('ffmpeg:', errText.trim().slice(0, 500)); });
  }

  // exact keyframe at/before t, so a copied (remuxed) stream's clock matches the real position
  async function keyframe(res, q) {
    const item = getItem(q.get('id'));
    const t = Math.max(0, parseFloat(q.get('t')) || 0);
    if (!item) { res.writeHead(404); return res.end(); }
    const send = (v) => { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(JSON.stringify({ t: v })); };
    if (t < 0.5) return send(0);
    execFile(ffprobe, ['-v', 'error', '-select_streams', 'v:0', '-skip_frame', 'nokey', '-read_intervals', `${Math.max(0, t - 20).toFixed(2)}%${(t + 0.05).toFixed(2)}`,
      '-show_entries', 'frame=pts_time,best_effort_timestamp_time', '-of', 'csv=p=0', item.file], { maxBuffer: 4 * 1024 * 1024, timeout: 8000 }, (err, out) => {
      if (err) return send(t);
      const times = String(out).split(/\r?\n/).map(l => parseFloat(l.split(',').find(x => x && x !== 'N/A'))).filter(x => isFinite(x) && x <= t + 0.01);
      send(times.length ? times[times.length - 1] : t);
    });
  }

  async function subtitle(req, res, q) {
    const item = getItem(q.get('id'));
    const key = q.get('key') || '';
    if (!item) { res.writeHead(404); return res.end(); }
    const head = { 'Content-Type': 'text/vtt; charset=utf-8', 'Cache-Control': 'no-cache' };
    if (key.startsWith('ext:')) {
      const sub = (item.subs || []).find(s => s.key === key);
      if (!sub) { res.writeHead(404); return res.end(); }
      if (sub.format === 'srt' || sub.format === 'vtt') {
        try {
          const txt = decodeText(await fsp.readFile(sub.path));
          res.writeHead(200, head);
          return res.end(sub.format === 'srt' ? srtToVtt(txt) : txt);
        } catch { res.writeHead(404); return res.end(); }
      }
      return pipeFfmpegSub(res, head, ['-i', sub.path, '-f', 'webvtt', 'pipe:1'], null);
    }
    if (key.startsWith('emb:')) {
      const idx = parseInt(key.slice(4), 10);
      const cacheFile = path.join(cacheDir, 'subs', crypto.createHash('sha1').update(item.file + '|' + idx + '|' + item.mtime).digest('hex') + '.vtt');
      if (fs.existsSync(cacheFile)) return sendFile(req, res, cacheFile, head['Content-Type']);
      return pipeFfmpegSub(res, head, ['-i', item.file, '-map', `0:s:${idx}`, '-f', 'webvtt', 'pipe:1'], cacheFile, req);
    }
    res.writeHead(400); res.end();
  }

  function pipeFfmpegSub(res, head, inputArgs, cacheFile, req) {
    const proc = spawn(ffmpeg, ['-hide_banner', '-loglevel', 'error', '-nostdin', ...inputArgs], { windowsHide: true });
    procs.add(proc);
    res.writeHead(200, head);
    const chunks = [];
    proc.stdout.on('data', d => { chunks.push(d); res.write(d); });
    proc.on('close', (code) => {
      procs.delete(proc);
      res.end();
      if (code === 0 && cacheFile) fs.writeFile(cacheFile, Buffer.concat(chunks), () => {});
    });
    if (req) req.on('close', () => { if (proc.exitCode === null) try { proc.kill('SIGKILL'); } catch { /* gone */ } });
  }

  async function tmdbImage(res, size, file) {
    if (!/^(w92|w154|w185|w300|w342|w500|w780|w1280|original|h632)$/.test(size) || !/^[A-Za-z0-9_-]+\.(jpg|png|svg|webp)$/.test(file)) { res.writeHead(400); return res.end(); }
    const local = path.join(cacheDir, 'tmdb', size + '_' + file);
    if (fs.existsSync(local)) {
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'image/jpeg', 'Cache-Control': 'max-age=31536000' });
      return fs.createReadStream(local).pipe(res);
    }
    try {
      const r = await fetch(`https://image.tmdb.org/t/p/${size}/${file}`);
      if (!r.ok) throw new Error(r.status);
      const buf = Buffer.from(await r.arrayBuffer());
      fs.writeFile(local, buf, () => {});
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'image/jpeg', 'Cache-Control': 'max-age=31536000' });
      res.end(buf);
    } catch { res.writeHead(404); res.end(); }
  }

  const server = http.createServer(async (req, res) => {
    const u = new URL(req.url, 'http://x');
    const q = u.searchParams;
    const p = decodeURIComponent(u.pathname);
    const authed = q.get('k') === token;
    try {
      if (p === '/media') {
        if (!authed) { res.writeHead(403); return res.end(); }
        const item = getItem(q.get('id'));
        if (!item) { res.writeHead(404); return res.end(); }
        return sendFile(req, res, item.file);
      }
      if (p === '/stream') { if (!authed) { res.writeHead(403); return res.end(); } return stream(req, res, q); }
      if (p === '/keyframe') { if (!authed) { res.writeHead(403); return res.end(); } return keyframe(res, q); }
      if (p === '/sub') { if (!authed) { res.writeHead(403); return res.end(); } return subtitle(req, res, q); }
      if (p.startsWith('/tmdbimg/')) { const [, , size, file] = p.split('/'); return tmdbImage(res, size, file); }
      if (p.startsWith('/cover/')) {
        const name = p.slice(7);
        if (!/^[a-f0-9]{12}\.(jpg|jpeg|png|webp)$/.test(name)) { res.writeHead(400); return res.end(); }
        res.setHeader('Cache-Control', 'max-age=31536000');
        return sendFile(req, res, path.join(coverDir, name));
      }
      if (p === '/limg') {
        const item = getItem(q.get('id'));
        const f = item && (q.get('kind') === 'backdrop' ? item.localBackdrop : item.localPoster);
        if (!f) { res.writeHead(404); return res.end(); }
        return sendFile(req, res, f);
      }
      // static UI
      const rel = p === '/' ? 'index.html' : p.replace(/^\/+/, '');
      const file = path.normalize(path.join(rendererDir, rel));
      if (!file.startsWith(rendererDir)) { res.writeHead(403); return res.end(); }
      return sendFile(req, res, file);
    } catch (e) {
      console.error(e);
      if (!res.headersSent) res.writeHead(500);
      res.end();
    }
  });

  const ready = new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server.address().port)));
  const shutdown = () => { for (const p of procs) try { p.kill('SIGKILL'); } catch { /* gone */ } server.close(); };
  return { ready, token, planPlayback, shutdown };
}

module.exports = { createServer, srtToVtt };
