/* Cotações para a Carteira (Cloudflare Worker / Freebuff Sites).
   Requer o segredo CHAVE (enviado no cabeçalho X-Chave).
   GET /?t=NVDA.US,VWCE.DE,^GSPC&r=5y&i=1mo
   Resposta: { ok:true, ts, itens:{ TICKER:{ p, ant, var, moeda, nome, t, divTtm, divs:[[ms,valor]], hist:[[ms,fecho]], fonte } } }
   Fonte principal: Yahoo Finance (gráfico). Alternativa: Stooq. */
const UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36';
const RANGES = { '1mo': 1, '3mo': 3, '6mo': 6, '1y': 12, '2y': 24, '5y': 60, '10y': 120, 'max': 100000 };
const INTERVALS = ['1d', '1wk', '1mo'];
const MAX_T = 25;

function yahooSym(t) {
  if (t === '^GSPC' || t === '^NDX' || t === '^DJI' || t.startsWith('^')) return t === '^GSPC' ? '^GSPC' : t;
  const m = t.match(/^([A-Z0-9\-]+)\.([A-Z]+)$/);
  if (!m) return t;
  const b = m[1], s = m[2];
  if (t === 'CSPX.US') return 'CSPX.L';
  const map = { US: '', UK: '.L', PT: '.LS', DE: '.DE', FR: '.FR', NL: '.AS', ES: '.MC', IT: '.MI', CH: '.SW', PL: '.WA', JP: '.T', HK: '.HK', CA: '.TO', AU: '.AX', BR: '.SA' };
  if (s in map) return b + map[s];
  return t;
}
function stooqSym(t) {
  if (t === '^GSPC') return '^spx';
  const m = t.match(/^([A-Z0-9\-]+)\.([A-Z]+)$/);
  const map = { US: 'us', UK: 'uk', PT: 'pt', DE: 'de', FR: 'fr', NL: 'nl', ES: 'es', IT: 'it', CH: 'ch', PL: 'pl', JP: 'jp', HK: 'hk', CA: 'ca', AU: 'au', BR: 'br' };
  if (!m) return t.toLowerCase() + '.us';
  const b = m[1], s = m[2];
  return b.toLowerCase() + '.' + (map[s] || s.toLowerCase());
}
function n2(v) { return Math.round(v * 100) / 100; }
function r4(v) { return Math.round(v * 10000) / 10000; }

async function getYahoo(t, r, i) {
  const ys = yahooSym(t);
  const u = 'https://query1.finance.yahoo.com/v8/finance/chart/' + encodeURIComponent(ys) + '?range=' + r + '&interval=' + i + '&events=div&includePrePost=false';
  let j = null;
  for (let tent = 0; tent < 2 && !j; tent++) {
    for (const host of ['query1', 'query2']) {
      try {
        const res = await fetch(u.replace('query1', host), { headers: { 'User-Agent': UA, 'Accept': 'application/json' }, signal: AbortSignal.timeout(7000) });
        if (!res.ok) continue;
        const jj = await res.json();
        if (jj && jj.chart && jj.chart.result && jj.chart.result[0]) { j = jj; break; }
      } catch (e) {}
    }
    if (!j && tent === 0) await new Promise(r => setTimeout(r, 250));
  }
  if (!j) return null;
  const res = j.chart.result[0], meta = res.meta || {};
  const ts = res.timestamp || [];
  const q = (res.indicators && res.indicators.quote && res.indicators.quote[0]) || {};
  const closes = q.close || [];
  const hist = [];
  for (let k = 0; k < ts.length; k++) {
    const c = closes[k];
    if (c !== null && c !== undefined && isFinite(c)) hist.push([ts[k] * 1000, n2(c)]);
  }
  let p = meta.regularMarketPrice;
  if (!(p > 0) && hist.length) p = hist[hist.length - 1][1];
  if (!(p > 0)) return null;
  const ant = (meta.chartPreviousClose > 0 ? meta.chartPreviousClose : (meta.previousClose > 0 ? meta.previousClose : null));
  const divs = [];
  const ev = (res.events && res.events.dividends) || {};
  for (const k in ev) {
    const d = ev[k];
    if (d && d.amount > 0 && d.date) divs.push([d.date * 1000, r4(d.amount)]);
  }
  divs.sort((a, b) => a[0] - b[0]);
  const agora = Date.now();
  let divTtm = 0;
  for (const d of divs) if (d[0] >= agora - 365.25 * 864e5) divTtm += d[1];
  return {
    p: n2(p), ant: ant ? n2(ant) : null, var: ant > 0 ? (p - ant) / ant : null,
    moeda: meta.currency || 'USD', nome: meta.shortName || meta.longName || ys,
    t: (meta.regularMarketTime && meta.regularMarketTime * 1000) || (hist.length ? hist[hist.length - 1][0] : agora),
    divTtm: r4(divTtm), divs: divs.slice(-30), hist: hist, fonte: 'yahoo'
  };
}

function csvLinhas(txt) {
  return txt.trim().split(/\r?\n/).map(l => l.split(','));
}

async function getStooq(t, r, i) {
  const ss = stooqSym(t), out = {};
  const urlL = 'https://stooq.com/q/l/?s=' + encodeURIComponent(ss) + '&f=sd2t2ohlcv&h&e=csv';
  try {
    const res = await fetch(urlL, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(8000) });
    if (res.ok) {
      const rows = csvLinhas(await res.text());
      if (rows.length > 1) {
        const c = parseFloat(rows[1][6]);
        if (c > 0) { out.p = n2(c); out.ant = null; out.var = null; out.fonte = 'stooq'; }
      }
    }
  } catch (e) {}
  // histórico mensal
  try {
    const urlD = 'https://stooq.com/q/d/l/?s=' + encodeURIComponent(ss) + '&i=m';
    const res = await fetch(urlD, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(8000) });
    if (res.ok) {
      const rows = csvLinhas(await res.text());
      const hist = [];
      for (let k = 1; k < rows.length; k++) {
        const d = rows[k][0], c = parseFloat(rows[k][4]);
        if (d && c > 0 && /^\d{4}-\d{2}-\d{2}$/.test(d)) hist.push([Date.parse(d + 'T00:00:00Z'), n2(c)]);
      }
      const n = RANGES[r] || 60;
      if (hist.length) out.hist = hist.slice(-n);
      if (!out.p && hist.length) out.p = hist[hist.length - 1][1];
    }
  } catch (e) {}
  return out.p > 0 ? out : null;
}

async function getPrev(ys) {
  try {
    const res = await fetch('https://query1.finance.yahoo.com/v8/finance/chart/' + encodeURIComponent(ys) + '?range=5d&interval=1d', { headers: { 'User-Agent': UA, 'Accept': 'application/json' }, signal: AbortSignal.timeout(8000) });
    if (!res.ok) return null;
    const j = await res.json();
    const m = j && j.chart && j.chart.result && j.chart.result[0] && j.chart.result[0].meta;
    return m && m.chartPreviousClose > 0 ? m.chartPreviousClose : null;
  } catch (e) { return null; }
}
async function getFx(cur, r, i) {
  const cod = (cur === 'GBp' ? 'GBP' : cur).toUpperCase();
  const par = 'EUR' + cod + '=X';
  for (let tent = 0; tent < 2; tent++) {
    for (const host of ['query1', 'query2']) {
      try {
        const res = await fetch('https://' + host + '.finance.yahoo.com/v8/finance/chart/' + encodeURIComponent(par) + '?range=' + r + '&interval=' + i, { headers: { 'User-Agent': UA, 'Accept': 'application/json' }, signal: AbortSignal.timeout(7000) });
        if (!res.ok) continue;
        const j = await res.json();
        const res0 = j && j.chart && j.chart.result && j.chart.result[0];
        if (!res0) continue;
        const ts = res0.timestamp || [], cl = (res0.indicators && res0.indicators.quote && res0.indicators.quote[0] && res0.indicators.quote[0].close) || [];
        const hist = [];
        for (let k = 0; k < ts.length; k++) if (cl[k] > 0) hist.push([ts[k] * 1000, cl[k]]);
        let now = res0.meta && res0.meta.regularMarketPrice;
        if (!(now > 0) && hist.length) now = hist[hist.length - 1][1];
        if (now > 0) return { now: now, hist: hist };
      } catch (e) {}
    }
    if (tent === 0) await new Promise(r2 => setTimeout(r2, 200));
  }
  // alternativa: Banco Central Europeu (Frankfurter)
  try {
    const dias = { '1mo': 45, '3mo': 110, '6mo': 210, '1y': 400, '2y': 780, '5y': 1900, '10y': 3800, 'max': 6000 }[r] || 1900;
    const ini = new Date(Date.now() - dias * 864e5).toISOString().slice(0, 10);
    const res = await fetch('https://api.frankfurter.app/' + ini + '..?from=EUR&to=' + cod, { headers: { 'Accept': 'application/json' }, signal: AbortSignal.timeout(7000) });
    if (res.ok) {
      const j = await res.json(), ra = j.rates || {}, hist = [];
      Object.keys(ra).sort().forEach(function (d) { const v = ra[d] && ra[d][cod]; if (v > 0) hist.push([Date.parse(d + 'T00:00:00Z'), v]); });
      if (hist.length) return { now: hist[hist.length - 1][1], hist: hist };
    }
    const res2 = await fetch('https://api.frankfurter.app/latest?from=EUR&to=' + cod, { headers: { 'Accept': 'application/json' }, signal: AbortSignal.timeout(7000) });
    if (res2.ok) { const j2 = await res2.json(); const v = j2.rates && j2.rates[cod]; if (v > 0) return { now: v, hist: [[Date.now(), v]] }; }
  } catch (e) {}
  return null;
}
function fxEm(fxHist, t) {
  if (!fxHist || !fxHist.length) return null;
  let best = fxHist[0];
  for (let k = 1; k < fxHist.length; k++) { if (Math.abs(fxHist[k][0] - t) < Math.abs(best[0] - t)) best = fxHist[k]; else if (fxHist[k][0] > t) break; }
  return best[1];
}
async function cotacao(t, r, i, forcar) {
  let y = null;
  if (forcar === 'stooq') { try { const s0 = await getStooq(t, r, i); if (s0) return { p: s0.p, ant: s0.ant || null, var: s0.var, moeda: 'USD', nome: yahooSym(t), t: Date.now(), divTtm: 0, divs: [], hist: s0.hist || [], fonte: 'stooq' }; } catch (e) {} return null; }
  try {
    const par = await Promise.all([getYahoo(t, r, i), getPrev(yahooSym(t))]);
    y = par[0];
    if (y && par[1] > 0) { y.ant = n2(par[1]); y.var = (y.p - y.ant) / y.ant; }
  } catch (e) { y = null; }
  if (y) return y;
  try {
    const s = await getStooq(t, r, i);
    if (s) return { p: s.p, ant: s.ant || null, var: s.var, moeda: 'USD', nome: yahooSym(t), t: Date.now(), divTtm: 0, divs: [], hist: s.hist || [], fonte: 'stooq' };
  } catch (e) {}
  return null;
}

function cabecalhosCors(origem) {
  return {
    'Access-Control-Allow-Origin': origem || '*',
    'Access-Control-Allow-Headers': 'X-Chave, Content-Type',
    'Access-Control-Allow-Methods': 'GET, OPTIONS',
    'Vary': 'Origin'
  };
}

export default {
  async fetch(req, env) {
    const origem = req.headers.get('Origin') || '';
    const cors = cabecalhosCors(origem);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (req.method !== 'GET') return new Response(JSON.stringify({ ok: false, erro: 'Método não permitido' }), { status: 405, headers: { 'Content-Type': 'application/json', ...cors } });
    const chave = String(env.CHAVE || '').trim();
    const dada = String(req.headers.get('X-Chave') || '').trim();
    if (!chave || !dada || dada !== chave) {
      return new Response(JSON.stringify({ ok: false, erro: 'Palavra-chave inválida' }), { status: 401, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...cors } });
    }
    const url = new URL(req.url);
    const tRaw = String(url.searchParams.get('t') || '').toUpperCase().trim();
    const lista = tRaw.split(',').map(x => x.trim()).filter(Boolean);
    if (!lista.length) return new Response(JSON.stringify({ ok: false, erro: 'Falta o parâmetro t' }), { status: 400, headers: { 'Content-Type': 'application/json', ...cors } });
    if (lista.length > MAX_T) return new Response(JSON.stringify({ ok: false, erro: 'Máximo ' + MAX_T + ' tickers por pedido' }), { status: 400, headers: { 'Content-Type': 'application/json', ...cors } });
    for (const t of lista) {
      if (!/^[A-Z0-9.^=\-]{1,20}$/.test(t)) return new Response(JSON.stringify({ ok: false, erro: 'Ticker inválido: ' + t }), { status: 400, headers: { 'Content-Type': 'application/json', ...cors } });
    }
    let r = url.searchParams.get('r') || '5y'; if (!(r in RANGES)) r = '5y';
    let i = url.searchParams.get('i') || '1mo'; if (!INTERVALS.includes(i)) i = '1mo';

    const cache = (typeof caches !== 'undefined' && caches.default) ? caches.default : null;
    const chaveCache = new Request('https://cotacoes.cache.local/v1?t=' + encodeURIComponent(lista.join(',')) + '&r=' + r + '&i=' + i);
    if (cache) {
      try { const hit = await cache.match(chaveCache); if (hit) { const h = new Headers(hit.headers); for (const k in cors) h.set(k, cors[k]); h.set('X-Cache', 'hit'); return new Response(hit.body, { status: hit.status, headers: h }); } } catch (e) {}
    }
    const itens = {};
    const fonte = url.searchParams.get('fonte');
    let idx = 0;
    async function trabalhador() {
      while (idx < lista.length) {
        const t = lista[idx++];
        const c = await cotacao(t, r, i, fonte);
        if (c) itens[t] = c; else itens[t] = { ok: 0, erro: 'sem dados' };
      }
    }
    await Promise.all([0, 1, 2, 3, 4].map(trabalhador));
    const moedas = {};
    for (const k in itens) { const it = itens[k]; if (it && it.p > 0) { it.moeda = it.moeda || 'USD'; if (it.moeda === 'EUR') { it.fx = 1; it.pEur = it.p; it.antEur = it.ant; it.histEur = it.hist || []; it.divTtmEur = it.divTtm || 0; } else moedas[it.moeda] = 1; } }
    await Promise.all(Object.keys(moedas).map(async (cur) => {
      const fx = await getFx(cur, r, i);
      for (const k in itens) {
        const it = itens[k]; if (!it || it.moeda !== cur) continue;
        if (!fx) { it.fx = null; it.pEur = null; continue; }
        const fator = cur === 'GBp' ? 100 : 1, fxNow = fx.now * fator;
        it.fx = r4(fxNow);
        it.pEur = n2(it.p / fxNow);
        it.antEur = it.ant ? n2(it.ant / fxNow) : null;
        it.divTtmEur = r4((it.divTtm || 0) / fxNow);
        it.histEur = (it.hist || []).map(function (h) { const f = fxEm(fx.hist, h[0]); return [h[0], n2(f ? h[1] / (f * fator) : h[1] / fxNow)]; });
      }
    }));
    const corpo = JSON.stringify({ ok: true, ts: Date.now(), r, i, itens });
    const todosOk = lista.every(function (t) { const x = itens[t]; return x && x.p > 0 && (x.moeda === 'EUR' || x.pEur > 0); });
    const headers = { ...cors, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': todosOk ? 'public, max-age=180' : 'no-store', 'X-Cache': 'miss' };
    const resp = new Response(corpo, { status: 200, headers });
    if (cache && todosOk) { try { await cache.put(chaveCache, new Response(corpo, { status: 200, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=180' } })); } catch (e) {} }
    return resp;
  }
};
