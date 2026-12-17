// TMDB client: matches library items, pulls posters/backdrops/logos/cast/trailers/episode info.
const API = 'https://api.themoviedb.org/3';

class Tmdb {
  constructor(getKey, getLang) {
    this.getKey = getKey;
    this.getLang = getLang;
  }

  async get(pathname, params = {}) {
    const key = (this.getKey() || '').trim();
    if (!key) throw new Error('No TMDB key');
    const url = new URL(API + pathname);
    for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, v);
    const headers = { accept: 'application/json' };
    if (key.length > 40) headers.Authorization = 'Bearer ' + key; else url.searchParams.set('api_key', key);
    for (let attempt = 0; attempt < 4; attempt++) {
      const res = await fetch(url, { headers });
      if (res.status === 429) { await new Promise(r => setTimeout(r, 1200 * (attempt + 1))); continue; }
      if (!res.ok) throw new Error('TMDB ' + res.status);
      return res.json();
    }
    throw new Error('TMDB rate limited');
  }

  async test() {
    await this.get('/configuration');
    return true;
  }

  async search(kind, query, year) {
    const lang = this.getLang();
    const params = { query, language: lang, include_adult: 'false' };
    if (year) params[kind === 'movie' ? 'year' : 'first_air_date_year'] = year;
    let r = await this.get(`/search/${kind}`, params);
    if (!r.results.length && year) { delete params.year; delete params.first_air_date_year; r = await this.get(`/search/${kind}`, params); }
    const stripped = query.replace(/\s+(us|uk|au|nz|ca)$/i, '').replace(/\s+(19|20)\d{2}$/, '');
    if (!r.results.length && stripped !== query) { params.query = stripped; r = await this.get(`/search/${kind}`, params); }
    return r.results.slice(0, 12).map(x => ({
      id: x.id, title: x.title || x.name, year: (x.release_date || x.first_air_date || '').slice(0, 4), poster: x.poster_path, overview: x.overview
    }));
  }

  pickTrailer(videos) {
    const list = (videos && videos.results) || [];
    const yt = list.filter(v => v.site === 'YouTube');
    const best = yt.find(v => v.type === 'Trailer' && v.official) || yt.find(v => v.type === 'Trailer') || yt.find(v => v.type === 'Teaser') || yt[0];
    return best ? best.key : null;
  }

  pickLogo(images) {
    const logos = (images && images.logos) || [];
    const l = logos.find(x => x.iso_639_1 === 'en') || logos.find(x => !x.iso_639_1) || logos[0];
    return l ? l.file_path : null;
  }

  async movie(id) {
    const d = await this.get(`/movie/${id}`, { language: this.getLang(), append_to_response: 'videos,credits,images,release_dates,recommendations', include_image_language: 'en,null', include_video_language: 'en,null' });
    let cert = null;
    const rd = (d.release_dates && d.release_dates.results) || [];
    const us = rd.find(r => r.iso_3166_1 === 'US') || rd[0];
    if (us) cert = (us.release_dates.find(x => x.certification) || {}).certification || null;
    return {
      tmdbId: d.id, kind: 'movie', title: d.title, originalTitle: d.original_title, tagline: d.tagline, overview: d.overview,
      year: (d.release_date || '').slice(0, 4), releaseDate: d.release_date, runtime: d.runtime, rating: d.vote_average, votes: d.vote_count,
      genres: (d.genres || []).map(g => g.name), poster: d.poster_path, backdrop: d.backdrop_path, logo: this.pickLogo(d.images),
      backdrops: ((d.images && d.images.backdrops) || []).slice(0, 6).map(b => b.file_path),
      trailer: this.pickTrailer(d.videos), certification: cert,
      cast: ((d.credits && d.credits.cast) || []).slice(0, 14).map(c => ({ name: c.name, character: c.character, photo: c.profile_path })),
      director: (((d.credits && d.credits.crew) || []).find(c => c.job === 'Director') || {}).name || null,
      collection: d.belongs_to_collection ? d.belongs_to_collection.name : null,
      fetched: Date.now()
    };
  }

  async tv(id, seasonNumbers) {
    const d = await this.get(`/tv/${id}`, { language: this.getLang(), append_to_response: 'videos,credits,images,content_ratings', include_image_language: 'en,null', include_video_language: 'en,null' });
    const cr = (d.content_ratings && d.content_ratings.results) || [];
    const us = cr.find(r => r.iso_3166_1 === 'US') || cr[0];
    const seasons = {};
    for (const n of seasonNumbers) {
      try {
        const s = await this.get(`/tv/${id}/season/${n}`, { language: this.getLang() });
        seasons[n] = {
          name: s.name, overview: s.overview, poster: s.poster_path, airDate: s.air_date,
          episodes: Object.fromEntries((s.episodes || []).map(e => [e.episode_number, { name: e.name, overview: e.overview, still: e.still_path, airDate: e.air_date, runtime: e.runtime, rating: e.vote_average }]))
        };
      } catch { /* season missing on TMDB */ }
    }
    return {
      tmdbId: d.id, kind: 'tv', title: d.name, tagline: d.tagline, overview: d.overview, year: (d.first_air_date || '').slice(0, 4),
      lastYear: (d.last_air_date || '').slice(0, 4), status: d.status, rating: d.vote_average, votes: d.vote_count,
      genres: (d.genres || []).map(g => g.name), poster: d.poster_path, backdrop: d.backdrop_path, logo: this.pickLogo(d.images),
      backdrops: ((d.images && d.images.backdrops) || []).slice(0, 6).map(b => b.file_path),
      trailer: this.pickTrailer(d.videos), certification: us ? us.rating : null, networks: (d.networks || []).map(n => n.name),
      cast: ((d.credits && d.credits.cast) || []).slice(0, 14).map(c => ({ name: c.name, character: c.character, photo: c.profile_path })),
      creators: (d.created_by || []).map(c => c.name), seasons, numberOfSeasons: d.number_of_seasons,
      fetched: Date.now()
    };
  }
}

// Match every library item that has no metadata yet. Runs with small concurrency.
async function enrichLibrary(tmdb, library, meta, { onProgress, force = false } = {}) {
  const jobs = [];
  for (const m of library.movies) if (force || !meta.movies[m.id]) jobs.push({ kind: 'movie', item: m });
  for (const s of library.shows) {
    const have = meta.shows[s.id];
    const missingSeason = have && s.seasons.some(n => !have.seasons || !have.seasons[n]);
    if (force || !have || missingSeason) jobs.push({ kind: 'tv', item: s });
  }
  let done = 0;
  const total = jobs.length;
  const worker = async () => {
    while (jobs.length) {
      const { kind, item } = jobs.shift();
      try {
        const override = meta.overrides[item.id];
        let tmdbId = override || (kind === 'movie' ? (meta.movies[item.id] || {}).tmdbId : (meta.shows[item.id] || {}).tmdbId);
        if (!tmdbId || force) {
          if (!override) {
            const res = await tmdb.search(kind, item.title, item.year);
            tmdbId = res[0] ? res[0].id : null;
          }
        }
        if (tmdbId) {
          if (kind === 'movie') meta.movies[item.id] = await tmdb.movie(tmdbId);
          else meta.shows[item.id] = await tmdb.tv(tmdbId, item.seasons);
        } else {
          (kind === 'movie' ? meta.movies : meta.shows)[item.id] = { notFound: true, fetched: Date.now() };
        }
      } catch (e) {
        if (/No TMDB key|401/.test(e.message)) { jobs.length = 0; throw e; }
      }
      done++;
      onProgress && onProgress({ done, total, current: item.title });
    }
  };
  await Promise.all([worker(), worker(), worker(), worker()]);
  return { done, total };
}

module.exports = { Tmdb, enrichLibrary };
