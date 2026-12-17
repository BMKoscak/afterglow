// Filename / folder-name parsing helpers for movies, episodes and music.
const path = require('path');

const VIDEO_EXT = new Set(['.mp4', '.m4v', '.mkv', '.avi', '.mov', '.wmv', '.webm', '.mpg', '.mpeg', '.ts', '.m2ts', '.flv', '.divx', '.ogv', '.3gp']);
const AUDIO_EXT = new Set(['.mp3', '.flac', '.m4a', '.aac', '.ogg', '.oga', '.opus', '.wav', '.wma', '.ape', '.aiff', '.aif', '.alac', '.wv']);
const SUB_EXT = new Set(['.srt', '.vtt', '.ass', '.ssa']);
const IMG_EXT = new Set(['.jpg', '.jpeg', '.png', '.webp']);

const JUNK = /\b(2160p|1080p|1080i|720p|576p|480p|4k|uhd|hdr10\+?|hdr|dv|dolby ?vision|bluray|blu-ray|bdrip|brrip|bdremux|remux|web-?dl|web-?rip|webrip|hdtv|dvdrip|dvdscr|hdrip|x264|x265|h\.?264|h\.?265|hevc|avc|xvid|divx|aac(2\.0|5\.1)?|ac3|eac3|ddp?5\.1|dts(-hd)?|truehd|atmos|10bit|8bit|proper|repack|extended|unrated|directors\.?cut|imax|multi|subbed|dubbed|yify|yts|rarbg|amzn|nf|dsnp|hmax|atvp)\b/i;

const LANGS = {
  en: 'English', eng: 'English', english: 'English', sl: 'Slovenian', slv: 'Slovenian', slo: 'Slovenian', slovenian: 'Slovenian', slovenski: 'Slovenian',
  hr: 'Croatian', hrv: 'Croatian', croatian: 'Croatian', sr: 'Serbian', srp: 'Serbian', serbian: 'Serbian', de: 'German', ger: 'German', deu: 'German', german: 'German',
  fr: 'French', fre: 'French', fra: 'French', french: 'French', es: 'Spanish', spa: 'Spanish', spanish: 'Spanish', it: 'Italian', ita: 'Italian', italian: 'Italian',
  pt: 'Portuguese', por: 'Portuguese', nl: 'Dutch', dut: 'Dutch', pl: 'Polish', pol: 'Polish', ru: 'Russian', rus: 'Russian', ja: 'Japanese', jpn: 'Japanese',
  zh: 'Chinese', chi: 'Chinese', ko: 'Korean', kor: 'Korean', sv: 'Swedish', swe: 'Swedish', cs: 'Czech', cze: 'Czech', hu: 'Hungarian', hun: 'Hungarian'
};

function langLabel(code) {
  if (!code) return null;
  return LANGS[String(code).toLowerCase()] || null;
}

function stripExt(name) {
  return name.slice(0, name.length - path.extname(name).length);
}

function tidy(s) {
  return s.replace(/[._]+/g, ' ').replace(/\s+-\s*$/, '').replace(/\s{2,}/g, ' ').trim();
}

// "The.Matrix.1999.1080p.BluRay.x264" -> { title: "The Matrix", year: 1999 }
function parseTitleYear(raw) {
  let s = raw.replace(/\[[^\]]*\]/g, ' ').replace(/\{[^}]*\}/g, ' ');
  let year = null;
  const paren = s.match(/\((19\d{2}|20\d{2})\)/);
  if (paren) {
    year = +paren[1];
    s = s.slice(0, paren.index);
  } else {
    // last plausible year that isn't the whole title (e.g. "2012" the movie)
    const re = /(?:^|[\s._\-(])((?:19|20)\d{2})(?=$|[\s._\-)])/g;
    let m, last = null;
    while ((m = re.exec(s))) if (m.index > 0) last = m;
    if (last) {
      year = +last[1];
      s = s.slice(0, last.index);
    }
  }
  s = s.replace(/\([^)]*\)/g, ' ');
  const j = s.match(JUNK);
  if (j && j.index > 0) s = s.slice(0, j.index);
  const title = tidy(s) || tidy(raw);
  return { title, year };
}

function seasonFromFolder(name) {
  if (/^specials?$/i.test(name)) return 0;
  const m = name.match(/(?:season|series|staffel|sezona|saison|temporada)[\s._-]*(\d{1,3})/i) || name.match(/^s(\d{1,3})$/i) || name.match(/\bs(\d{1,2})\b/i);
  return m ? +m[1] : null;
}

// Returns { season, episode, episodeEnd, title, show } or null
function parseEpisode(fileName) {
  const base = stripExt(fileName);
  const pats = [
    /^(.*?)[\s._\-[]*s(\d{1,3})[\s._-]*e(\d{1,4})(?:[\s._-]*(?:e|-)(\d{1,4}))?(.*)$/i,
    /^(.*?)[\s._\-[]*(\d{1,2})x(\d{2,3})(?:[-x](\d{2,3}))?(.*)$/i,
    /^(.*?)[\s._-]*season[\s._-]*(\d{1,3})[\s._-]*episode[\s._-]*(\d{1,4})()(.*)$/i
  ];
  for (const re of pats) {
    const m = base.match(re);
    if (m) {
      return {
        show: tidy(m[1]) || null,
        season: +m[2],
        episode: +m[3],
        episodeEnd: m[4] ? +m[4] : null,
        title: cleanEpisodeTitle(m[5])
      };
    }
  }
  const e = base.match(/^(.*?)(?:^|[\s._-])(?:ep?|episode|epizoda)[\s._-]*(\d{1,4})(.*)$/i);
  if (e) return { show: tidy(e[1]) || null, season: null, episode: +e[2], episodeEnd: null, title: cleanEpisodeTitle(e[3]) };
  const lead = base.match(/^(\d{1,3})(?:[\s._-]+(.*))?$/);
  if (lead) return { show: null, season: null, episode: +lead[1], episodeEnd: null, title: cleanEpisodeTitle(lead[2] || '') };
  return null;
}

function cleanEpisodeTitle(rest) {
  if (!rest) return null;
  let s = rest.replace(/\[[^\]]*\]/g, ' ');
  const j = s.match(JUNK);
  if (j) s = s.slice(0, j.index);
  s = tidy(s).replace(/^[-\s]+|[-\s]+$/g, '');
  return s.length > 1 ? s : null;
}

// "Artist - Title (Official Video) [4K]" -> { artist, title }
function parseMusicVideo(fileName, parentFolder) {
  let base = stripExt(fileName).replace(/\[[^\]]*\]/g, ' ');
  base = base.replace(/\((?:official|lyric|music|audio|hd|4k|hq|video)[^)]*\)/gi, ' ');
  base = tidy(base);
  const parts = base.split(/\s+[-–—]\s+/);
  if (parts.length >= 2) return { artist: parts[0].trim(), title: parts.slice(1).join(' - ').trim() };
  return { artist: parentFolder || 'Unknown Artist', title: base };
}

// "01 - Song name" / "01. Song name" / "1-01 Song" -> { track, disc, title }
function parseTrackFile(fileName) {
  const base = stripExt(fileName);
  let m = base.match(/^(\d)-(\d{1,3})[\s._-]+(.*)$/);
  if (m) return { disc: +m[1], track: +m[2], title: tidy(m[3]) };
  m = base.match(/^(\d{1,3})[\s._-]+(?:.*?\s-\s)?(.*)$/);
  if (m) return { disc: null, track: +m[1], title: tidy(m[2]) };
  const dash = base.split(/\s+-\s+/);
  if (dash.length >= 2) return { disc: null, track: null, title: tidy(dash[dash.length - 1]), artist: tidy(dash[0]) };
  return { disc: null, track: null, title: tidy(base) };
}

// subtitle language from "Movie.en.srt", "Movie.English.forced.srt", "2_English.srt"
function parseSubLang(fileName) {
  const base = stripExt(fileName).toLowerCase();
  const tokens = base.split(/[\s._\-()[\]]+/).filter(Boolean);
  const forced = tokens.includes('forced');
  const sdh = tokens.includes('sdh') || tokens.includes('cc');
  for (let i = tokens.length - 1; i >= 0; i--) {
    const l = langLabel(tokens[i]);
    if (l) return { lang: tokens[i], label: l + (forced ? ' (Forced)' : sdh ? ' (SDH)' : ''), forced };
  }
  return { lang: null, label: tidy(stripExt(fileName)), forced };
}

function isSample(p) {
  return /(^|[\\/._\s-])(sample|trailer|featurette|behind[\s._-]?the[\s._-]?scenes|deleted[\s._-]?scenes?)([\\/._\s-]|$)/i.test(p);
}

function isExtrasDir(name) {
  return /^(extras?|featurettes?|behind the scenes|deleted scenes|interviews|samples?|trailers?|bonus|specials? features)$/i.test(name);
}

module.exports = {
  VIDEO_EXT, AUDIO_EXT, SUB_EXT, IMG_EXT,
  parseTitleYear, parseEpisode, seasonFromFolder, parseMusicVideo, parseTrackFile, parseSubLang,
  langLabel, isSample, isExtrasDir, tidy, stripExt
};
