/* Siap SKD versi web: logika inti, porting dari aplikasi Android (domain/, ui/components/). */
'use strict';

// ---------- Utilitas ----------
const $ = (s, el = document) => el.querySelector(s);
const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const shuffle = (a) => { const r = a.slice(); for (let i = r.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; } return r; };
const dayStr = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const today = () => dayStr(new Date());
const DAY = 864e5;
const clock = (sec) => { sec = Math.max(0, Math.round(sec)); const h = Math.floor(sec / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60; return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(s).padStart(2, '0'); };
const fmt1 = (x) => x.toFixed(1).replace('.', ',');

// ---------- Konfigurasi skor (KepmenPANRB 674/2026) ----------
const CFG = {
  counts: { TWK: 30, TIU: 35, TKP: 45 }, dur: 6000, durNetra: 7800,
  cat: {
    UMUM: { label: 'Umum', TWK: 65, TIU: 80, TKP: 166 },
    CUMLAUDE: { label: 'Cumlaude / diaspora', cum: 311, TIU: 85 },
    DISABILITAS: { label: 'Disabilitas / putra-putri Papua', cum: 286, TIU: 60 }
  }
};
const SUBS = ['TWK', 'TIU', 'TKP'];
const SUBNAME = { TWK: 'Tes Wawasan Kebangsaan', TIU: 'Tes Intelegensia Umum', TKP: 'Tes Karakteristik Pribadi' };

// ---------- Data ----------
const DATA = { Q: [], byId: new Map(), byTag: new Map(), pages: [], version: '' };
function indexBank(bank) {
  DATA.version = bank.version; DATA.Q = bank.questions;
  for (const q of DATA.Q) {
    q.max = Math.max(...q.o.map((o) => o[2]));
    DATA.byId.set(q.id, q);
    if (!DATA.byTag.has(q.t)) DATA.byTag.set(q.t, []);
    DATA.byTag.get(q.t).push(q);
  }
}
const scoreFor = (q, key) => { const o = q.o.find((x) => x[0] === key); return o ? o[2] : 0; };
const keyOpt = (q) => q.o.find((o) => o[2] === q.max);
const isCorrect = (q, score) => (q.s === 'TKP' ? score >= 4 : score === q.max);

// ---------- Nama tampilan (nama internal lama tetap dipakai di id soal) ----------
const LABELS = { pilar_negara: 'Empat konsensus kebangsaan', bahasa_negara: 'Bahasa Indonesia', tik: 'Adaptasi TIK', uud_1945: 'UUD 1945', nkri: 'NKRI', matriks: 'Penalaran matriks', analogi_gambar: 'Analogi gambar', pemahaman_bacaan: 'Pemahaman bacaan', penalaran_induktif: 'Penalaran induktif', perbandingan_kuantitatif: 'Perbandingan kuantitatif', deret_angka: 'Deret angka', soal_cerita: 'Soal cerita', kode_etik_asn: 'Kode etik ASN', bhinneka_tunggal_ika: 'Bhinneka Tunggal Ika', anti_radikalisme: 'Anti radikalisme', pelayanan_publik: 'Pelayanan publik', jejaring_kerja: 'Jejaring kerja', sosial_budaya: 'Sosial budaya' };
const tagLabel = (t) => LABELS[t] || (t.charAt(0).toUpperCase() + t.slice(1)).replace(/_/g, ' ');

// ---------- Jalur belajar (domain/LearningPath.kt) ----------
const PATH_ORDER = ['pancasila', 'uud_1945', 'nkri', 'bhinneka_tunggal_ika', 'sejarah_pergerakan', 'proklamasi_kemerdekaan', 'identitas_nasional', 'wawasan_nusantara', 'antikorupsi', 'kode_etik_asn', 'konflik_kepentingan', 'dasar_hukum', 'nilai_bela_negara', 'sishankamrata', 'ejaan', 'kata_baku', 'kalimat_efektif', 'paragraf', 'pemahaman_bacaan', 'berhitung', 'deret_angka', 'perbandingan_kuantitatif', 'soal_cerita', 'silogisme', 'penalaran_induktif', 'analitis', 'serial', 'analogi_gambar', 'matriks', 'pelayanan_publik', 'jejaring_kerja', 'sosial_budaya', 'tik', 'profesionalisme', 'anti_radikalisme'];
const PATH_TITLES = { uud_1945: 'UUD 1945', nkri: 'NKRI dan ketatanegaraan', bhinneka_tunggal_ika: 'Bhinneka Tunggal Ika', kode_etik_asn: 'Kode etik ASN', dasar_hukum: 'Dasar hukum bela negara', nilai_bela_negara: 'Nilai bela negara', sishankamrata: 'Sishankamrata', deret_angka: 'Deret angka dan huruf', penalaran_induktif: 'Penalaran induktif', analogi_gambar: 'Analogi gambar', matriks: 'Penalaran matriks', serial: 'Serial gambar', pemahaman_bacaan: 'Pemahaman bacaan', tik: 'Adaptasi TIK', anti_radikalisme: 'Anti radikalisme' };
const PER_LESSON = 8, MAX_LESSONS = 5;
function jhash(s) { let h = 0; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) | 0; return h; }
const mix = (id) => Math.imul(jhash(id), -1640531535);
let PATH = null;
function buildPath() {
  const rank = new Map(PATH_ORDER.map((t, i) => [t, i]));
  const units = [];
  for (const [tag, items] of DATA.byTag) {
    const count = Math.min(MAX_LESSONS, Math.max(1, Math.floor(items.length / PER_LESSON)));
    const take = items.length < PER_LESSON ? items.length : count * PER_LESSON;
    const chosen = items.slice().sort((a, b) => mix(a.id) - mix(b.id)).slice(0, take)
      .sort((a, b) => a.d - b.d || mix(a.id) - mix(b.id));
    const size = items.length < PER_LESSON ? items.length : PER_LESSON;
    const lessons = [];
    for (let i = 0; i < chosen.length; i += size) lessons.push({ id: tag + ':' + lessons.length, index: lessons.length, ids: chosen.slice(i, i + size).map((q) => q.id) });
    units.push({ s: items[0].s, g: items[0].g, tag, title: PATH_TITLES[tag] || tagLabel(tag), total: items.length, lessons });
  }
  units.sort((a, b) => SUBS.indexOf(a.s) - SUBS.indexOf(b.s) || (rank.get(a.tag) ?? 999) - (rank.get(b.tag) ?? 999) || a.tag.localeCompare(b.tag));
  PATH = units;
  return units;
}

// ---------- Bentuk soal (domain/Exercises.kt) ----------
const ANSWER_RE = /^(Rp\s?)?([-−]?\d{1,3}(?:\.\d{3})+|[-−]?\d+)(?:,(\d+))?(\s*[A-Za-z%²³/ ]+)?$/;
const TYPE_TAGS = new Set(['berhitung', 'deret_angka', 'soal_cerita']);
const CHOOSE_WORDS = /\b(berikut|kecuali|bukan|manakah|pilihan|di antara|terbesar|terkecil|paling|benar|salah|tidak)\b/i;
function parseNumber(input) {
  const t = String(input).trim().replace(/−/g, '-').replace(/ /g, '');
  if (!t || t === '-') return null;
  const v = Number(t.replace(/\./g, '').replace(',', '.'));
  return Number.isFinite(v) ? v : null;
}
function numericAnswer(text) {
  const t = text.trim(), m = ANSWER_RE.exec(t);
  if (!m) return null;
  const whole = m[2].replace(/\./g, '').replace('−', '-');
  const value = Number(m[3] ? whole + '.' + m[3] : whole);
  return { value, prefix: (m[1] || '').trim(), suffix: (m[4] || '').trim(), display: t };
}
const typeable = (q) => (q.s === 'TIU' && TYPE_TAGS.has(q.t) && !CHOOSE_WORDS.test(q.q)) ? numericAnswer(keyOpt(q)[1]) : null;
function exerciseFor(q, pos) {
  const key = keyOpt(q);
  if (q.s === 'TKP') {
    if (Math.random() < 0.4) {
      const wanted = q.d === 1 ? [1, 2] : q.d === 2 ? [2, 3] : [3, 4];
      const others = q.o.filter((o) => o[0] !== key[0]);
      const pool = others.filter((o) => wanted.includes(o[2]));
      const other = (pool.length ? pool : others)[Math.floor(Math.random() * (pool.length || others.length))];
      return { kind: 'pick', q, pair: Math.random() < 0.5 ? [key, other] : [other, key] };
    }
    return { kind: 'choice', q };
  }
  const num = typeable(q);
  if (num && Math.random() < 0.5) return { kind: 'type', q, num };
  if (pos > 0 && Math.random() < 0.3) {
    const shown = Math.random() < 0.5 ? key : shuffle(q.o.filter((o) => o[0] !== key[0]))[0];
    return { kind: 'tf', q, shown };
  }
  return { kind: 'choice', q };
}
const retryOf = (e) => (e.kind === 'type' ? e : { kind: 'choice', q: e.q });
function evaluate(e, r) {
  const q = e.q, key = keyOpt(q);
  if (e.kind === 'choice') { const sc = scoreFor(q, r); return { correct: isCorrect(q, sc), key: r, score: sc }; }
  if (e.kind === 'tf') {
    const isKey = e.shown[2] === q.max, correct = r === isKey;
    const rec = correct ? key[0] : (r ? e.shown[0] : null);
    return { correct, key: rec, score: scoreFor(q, rec) };
  }
  if (e.kind === 'type') { const v = parseNumber(r), ok = v !== null && Math.abs(v - e.num.value) < 1e-9; return { correct: ok, key: ok ? key[0] : null, score: ok ? q.max : 0 }; }
  if (e.kind === 'pick') { const c = q.o.find((o) => o[0] === r), other = e.pair.find((o) => o[0] !== r); return { correct: c[2] > other[2], key: r, score: c[2] }; }
  return { correct: false, key: null, score: 0 };
}

// ---------- Penilaian CAT (domain/Scoring.kt) ----------
function scoreSkd(items, answers, catKey) {
  const pg = CFG.cat[catKey] || CFG.cat.UMUM;
  const per = {};
  for (const st of SUBS) {
    const qs = items.filter((q) => q.s === st);
    const score = qs.reduce((a, q) => a + scoreFor(q, answers[q.id]), 0);
    const thr = pg[st] ?? null;
    per[st] = { score, max: CFG.counts[st] * 5, pg: thr, pass: thr == null ? true : score >= thr, answered: qs.filter((q) => answers[q.id] != null).length, total: qs.length };
  }
  const total = SUBS.reduce((a, st) => a + per[st].score, 0);
  const passAll = pg.cum ? total >= pg.cum && per.TIU.pass : SUBS.every((st) => per[st].pass);
  return { per, total, passAll };
}

// ---------- Penyusun paket (domain/TryoutComposer.kt) ----------
function pick(pool, seen, count) {
  if (!pool.length || count <= 0) return [];
  const byTag = new Map();
  for (const q of pool) { if (!byTag.has(q.t)) byTag.set(q.t, []); byTag.get(q.t).push(q); }
  const total = pool.length, quota = new Map();
  for (const [t, qs] of byTag) quota.set(t, Math.floor(qs.length * count / total));
  let rem = count - [...quota.values()].reduce((a, b) => a + b, 0);
  [...byTag.entries()].sort((a, b) => (b[1].length * count % total) - (a[1].length * count % total)).forEach(([t]) => { if (rem > 0) { quota.set(t, quota.get(t) + 1); rem--; } });
  let chosen = [];
  for (const [t, n] of quota) { const qs = byTag.get(t); chosen = chosen.concat(shuffle(qs.filter((q) => !seen.has(q.id))).concat(shuffle(qs.filter((q) => seen.has(q.id)))).slice(0, n)); }
  if (chosen.length < count) {
    const used = new Set(chosen.map((q) => q.id)), rest = pool.filter((q) => !used.has(q.id));
    chosen = chosen.concat(shuffle(rest.filter((q) => !seen.has(q.id))).concat(shuffle(rest.filter((q) => seen.has(q.id)))).slice(0, count - chosen.length));
  }
  return shuffle(chosen);
}
const composeTryout = (seen) => SUBS.flatMap((st) => pick(DATA.Q.filter((q) => q.s === st), seen, CFG.counts[st]));
function composeDaily(seen, weakTags) {
  const counts = { TWK: 4, TIU: 5, TKP: 6 };
  return SUBS.flatMap((st) => {
    const n = counts[st], sub = DATA.Q.filter((q) => q.s === st), weak = sub.filter((q) => weakTags.includes(q.t));
    const fromWeak = pick(weak, seen, Math.min(Math.floor((n * 7 + 9) / 10), weak.length));
    const ids = new Set(fromWeak.map((q) => q.id));
    return shuffle(fromWeak.concat(pick(sub.filter((q) => !ids.has(q.id)), seen, n - fromWeak.length)));
  });
}

// ---------- Kekuatan dan streak (domain/Strength.kt, Streak.kt) ----------
function strength(st) {
  if (!st || st.a < 3 || !st.m) return 'BELUM';
  const r = st.s / st.m;
  return r < 0.6 ? 'LEMAH' : r < 0.8 ? 'SEDANG' : 'KUAT';
}
const STRENGTH_LABEL = { LEMAH: 'Lemah', SEDANG: 'Sedang', KUAT: 'Kuat', BELUM: 'Belum ada data' };
/** Hari berturut-turut dengan aktivitas, dihitung mundur dari hari ini (atau kemarin bila hari ini belum). */
function streakOf(days) {
  const set = new Set(days), d = new Date();
  if (!set.has(dayStr(d))) d.setDate(d.getDate() - 1);
  let n = 0;
  while (set.has(dayStr(d))) { n++; d.setDate(d.getDate() - 1); }
  return n;
}

// ---------- Trik cepat per jenis soal TIU (domain/Tricks.kt) ----------
const TRICKS = {
  berhitung: ['Sederhanakan dulu sebelum menghitung: coret faktor yang sama di pembilang dan penyebut.', 'Kali 25 = kali 100 lalu bagi 4. Kali 5 = kali 10 lalu bagi 2.', 'a² − b² = (a − b)(a + b) dan a² + b² = (a + b)² − 2ab.', 'Soal "paling dekat": bulatkan angkanya dulu, lalu pilih opsi terdekat.'],
  deret_angka: ['Tulis selisih antarsuku. Belum berpola? Cari selisih tingkat dua, atau coba kali dan bagi.', 'Cek deret loncat: suku ke-1, 3, 5 dan suku ke-2, 4, 6 bisa punya pola sendiri.', 'Hafalkan kuadrat (1, 4, 9, 16, 25), kubik (1, 8, 27, 64), dan prima (2, 3, 5, 7, 11, 13).', 'Deret huruf: ubah ke angka, A = 1 sampai Z = 26.', 'Lewat 30 detik belum ketemu? Tebak, tandai ragu, lanjut.'],
  perbandingan_kuantitatif: ['Ada variabel? Uji 2 sampai 3 nilai, termasuk 0, 1, pecahan, atau negatif bila diizinkan.', 'Urutannya berubah saat nilai diganti? Jawabannya "tidak dapat ditentukan".', 'Jangan pilih P = Q hanya karena bentuknya mirip. Hitung atau uji nilainya.', 'Bandingkan pecahan dengan kali silang: a/b dan c/d, bandingkan a × d dengan b × c.', 'Tiga data: ubah ke bentuk yang sama (desimal atau penyebut sama), lalu urutkan.'],
  soal_cerita: ['Tulis yang diketahui sebagai satu persamaan sebelum menghitung.', 'Kerja bersama: 1/t = 1/a + 1/b.', 'Kecepatan rata-rata pulang-pergi = 2 × v₁ × v₂ ÷ (v₁ + v₂), bukan rata-rata biasa.', 'Selisih umur dua orang selalu tetap dari tahun ke tahun.', 'Himpunan: n(A ∪ B) = n(A) + n(B) − n(A ∩ B).', 'Bingung menyusun persamaan? Masukkan opsi jawaban ke soal satu per satu.'],
  silogisme: ['Semua A adalah B, dan x adalah A: pasti x adalah B.', 'Jika p maka q, dan q tidak terjadi: pasti p tidak terjadi.', 'Jika p maka q, dan q terjadi: belum tentu p. Pilih "tidak dapat disimpulkan" bila tak ada opsi lain yang pasti.', 'Dua premis "tidak ada" tidak menghasilkan kesimpulan.', 'Pakai isi premis saja, abaikan pengetahuan umum.'],
  penalaran_induktif: ['Pilih kesimpulan yang didukung semua data, bukan sebagian.', 'Waspadai "semua", "pasti", "selalu" kalau datanya hanya sampel.', 'Tren: cek yang tetap itu selisihnya atau persentasenya.', 'Klaim sebab-akibat butuh pembanding. Kalau kelompok pembanding naik sama besar, sebabnya hal lain.', 'Sampel yang tidak acak tidak bisa mewakili semua orang.'],
  analitis: ['Gambar tabel atau garis posisi dulu, isi syarat yang pasti lebih awal.', 'Mulai dari syarat paling membatasi, misalnya "di ujung" atau "tidak bersebelahan".', 'Soal "pasti benar": cari satu susunan sah yang menggugurkan opsi.', 'Meja bundar: tetapkan satu orang sebagai patokan supaya putaran tidak dihitung dobel.'],
  analogi_gambar: ['Bandingkan gambar 1 dan 2: apa yang berputar, bergeser, berubah isi, atau bertambah?', 'Terapkan perubahan yang sama, ke arah yang sama, pada gambar 3.', 'Lacak satu elemen dulu (misalnya kotak hitam), baru elemen lain.'],
  serial: ['Lacak satu elemen dari gambar ke gambar: arah putar dan besar langkahnya.', 'Pola bisa bergantian antara gambar ganjil dan genap.', 'Putaran 45° per langkah kembali ke posisi awal setelah 8 langkah.'],
  matriks: ['Baca per baris dulu, lalu per kolom. Jawaban harus cocok dengan keduanya.', 'Cari atribut yang muncul tepat sekali di setiap baris: bentuk, isi, atau jumlah.', 'Grid: coba aturan gabung, sel ketiga = gabungan sel pertama dan kedua, atau hanya bagian yang berbeda.', 'Coret opsi yang hanya cocok dengan aturan baris tetapi tidak dengan kolom.']
};

// ---------- Notasi matematika (ui/components/MathText.kt) ----------
const FRAC_RE = /(?<![\w.,/])(\d+|[a-zA-Z])\/(?!(?:19|20)\d\d(?![\w/]))(\d+|[a-zA-Z])(?![\w/])/g;
const POW_RE = /(\d+|[a-zA-Z]|\))\^\(([^)]+)\)|(\d+|[a-zA-Z]|\))\^(\d+)/g;
const TIMES_RE = /(?<=[\d%)])\s+[x*]\s+(?=[\d(])/g;
/** Teks (sudah mentah) menjadi HTML: pecahan bersusun, pangkat superskrip, tanda kali ×. */
function mathHTML(src) {
  const text = String(src).replace(TIMES_RE, ' × ');
  let out = '', i = 0;
  while (i < text.length) {
    FRAC_RE.lastIndex = i; POW_RE.lastIndex = i;
    const f = FRAC_RE.exec(text), p = POW_RE.exec(text);
    const next = [f, p].filter(Boolean).sort((a, b) => a.index - b.index)[0];
    if (!next) break;
    let before = text.slice(i, next.index);
    if (next === f) {
      before = before.replace(/(\d) $/, '$1');
      out += esc(before) + `<span class="frac" role="img" aria-label="${esc(f[1])} per ${esc(f[2])}"><span>${esc(f[1])}</span><span>${esc(f[2])}</span></span>`;
    } else {
      const base = p[1] || p[3], ex = p[2] || p[4];
      out += esc(before) + esc(base) + `<sup>${esc(ex.replace('/', '⁄'))}</sup>`;
    }
    i = next.index + next[0].length;
  }
  return out + esc(text.slice(i));
}
const NUMLINE_RE = /^[\s\d.,:;=+−\-×÷*/%√∛^()?…<>≤≥PQR]+$/;
const isNumericLine = (l) => l.length >= 3 && NUMLINE_RE.test(l) && /\d/.test(l);
/** Isi teks soal/opsi/pembahasan: TIU pakai notasi matematika, lainnya teks biasa. */
const textHTML = (q, t) => (q.s === 'TIU' ? mathHTML(t) : esc(t));

// ---------- Gambar figural (ui/components/Figure.kt) ----------
const GRID_ROW = /^[.#ox/\\^]{3}$/;
function parseFigure(text) {
  const t = String(text).trim(), lines = t.split('\n').map((l) => l.trim());
  if (lines.length === 3 && lines.every((l) => GRID_ROW.test(l))) return { grid: lines };
  if (t.startsWith('bentuk=')) {
    const kv = {};
    t.split(';').forEach((part) => { const [k, v] = part.split('=').map((x) => x && x.trim()); if (k && v !== undefined) kv[k] = v; });
    return { shape: kv.bentuk || 'persegi', fill: kv.isi || 'putih', rot: +kv.rotasi || 0, dots: +kv.titik || 0, arrow: kv.panah || null, size: kv.ukuran || 'sedang', lines: +kv.garis || 0 };
  }
  return null;
}
function parseFiguralStem(stem) {
  const m = /^\[(grid|bentuk|matriks)]\s*/.exec(stem);
  if (!m) return null;
  const body = stem.slice(m[0].length).split('\n'), figs = [];
  let intro = '', tail = '', i = 0;
  while (i < body.length) {
    const line = body[i].trim(), h = /^Gambar (\d+):\s*(.*)$/.exec(line);
    if (h) {
      const label = h[1], inline = h[2].trim();
      if (inline) { const f = parseFigure(inline); if (f) figs.push([label, f]); i++; }
      else { const f = parseFigure(body.slice(i + 1, i + 4).map((x) => x.trim()).join('\n')); if (f) figs.push([label, f]); i += 4; }
    } else { if (!figs.length) intro += line + ' '; else tail += line + ' '; i++; }
  }
  return { figs, intro: intro.trim(), question: tail.trim(), matrix: m[1] === 'matriks' };
}
function poly(cx, cy, r, n, start) {
  const pts = [];
  for (let k = 0; k < n; k++) { const a = (start + 360 / n * k) * Math.PI / 180; pts.push((cx + r * Math.cos(a)).toFixed(2) + ',' + (cy + r * Math.sin(a)).toFixed(2)); }
  return `<polygon points="${pts.join(' ')}"/>`;
}
function figureSVG(f, label) {
  let g = '';
  if (f.grid) {
    const c = 100 / 3, sw = c * 0.09, pad = c * 0.16;
    g += `<g class="gl">${[1, 2].map((k) => `<line x1="${c * k}" y1="0" x2="${c * k}" y2="100"/><line x1="0" y1="${c * k}" x2="100" y2="${c * k}"/>`).join('')}</g>`;
    f.grid.forEach((row, r) => [...row].forEach((ch, col) => {
      const x = col * c, y = r * c, cx = x + c / 2, cy = y + c / 2;
      const ln = (x1, y1, x2, y2) => `<line class="sk" stroke-width="${sw}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>`;
      if (ch === '#') g += `<rect class="fk" x="${x + pad}" y="${y + pad}" width="${c - 2 * pad}" height="${c - 2 * pad}"/>`;
      else if (ch === 'o') g += `<circle class="sk nf" stroke-width="${sw}" cx="${cx}" cy="${cy}" r="${c / 2 - pad}"/>`;
      else if (ch === 'x') g += ln(x + pad, y + pad, x + c - pad, y + c - pad) + ln(x + c - pad, y + pad, x + pad, y + c - pad);
      else if (ch === '/') g += ln(x + pad, y + c - pad, x + c - pad, y + pad);
      else if (ch === '\\') g += ln(x + pad, y + pad, x + c - pad, y + c - pad);
      else if (ch === '^') g += `<polygon class="fk" points="${cx},${y + pad} ${x + c - pad},${y + c - pad} ${x + pad},${y + c - pad}"/>`;
    }));
  } else {
    const sc = f.size === 'kecil' ? 0.5 : f.size === 'besar' ? 0.9 : 0.7, r = 50 * sc, cx = 50, cy = 50;
    const fillCls = f.fill === 'hitam' ? 'fk' : f.fill === 'abu' ? 'fa' : 'fw', on = f.fill === 'hitam' ? 'so' : 'sk', onF = f.fill === 'hitam' ? 'fo' : 'fk';
    let shape;
    switch (f.shape) {
      case 'lingkaran': shape = `<circle cx="${cx}" cy="${cy}" r="${r}"/>`; break;
      case 'segitiga': shape = poly(cx, cy, r, 3, -90); break;
      case 'segilima': shape = poly(cx, cy, r, 5, -90); break;
      case 'segienam': shape = poly(cx, cy, r, 6, 0); break;
      case 'segitujuh': shape = poly(cx, cy, r, 7, -90); break;
      case 'segidelapan': shape = poly(cx, cy, r, 8, 22.5); break;
      case 'belah ketupat': shape = `<polygon points="${cx},${cy - r} ${cx + r * 0.65},${cy} ${cx},${cy + r} ${cx - r * 0.65},${cy}"/>`; break;
      case 'trapesium': shape = `<polygon points="${cx - r * 0.55},${cy - r * 0.6} ${cx + r * 0.55},${cy - r * 0.6} ${cx + r},${cy + r * 0.6} ${cx - r},${cy + r * 0.6}"/>`; break;
      case 'layang-layang': shape = `<polygon points="${cx},${cy - r} ${cx + r * 0.7},${cy - r * 0.2} ${cx},${cy + r} ${cx - r * 0.7},${cy - r * 0.2}"/>`; break;
      default: shape = poly(cx, cy, r, 4, -45);
    }
    g += `<g class="${fillCls} sk" stroke-width="3.5" transform="rotate(${f.rot} 50 50)">${shape}</g>`;
    if (f.lines > 0) { const span = r * 1.1, gap = span / (f.lines + 1); for (let k = 1; k <= f.lines; k++) { const y = cy - span / 2 + gap * k; g += `<line class="${on}" stroke-width="3.5" x1="${cx - r * 0.45}" y1="${y}" x2="${cx + r * 0.45}" y2="${y}"/>`; } }
    if (f.dots > 0) {
      const cols = Math.ceil(Math.sqrt(f.dots)), rows = Math.ceil(f.dots / cols), area = r, step = cols > 1 ? area / (cols - 1) : 0, stepY = rows > 1 ? area / (rows - 1) : 0;
      const dr = Math.min(3.5, cols > 1 ? step / 3.2 : 3.5); let n = 0;
      for (let ri = 0; ri < rows; ri++) for (let ci = 0; ci < cols; ci++) { if (n++ >= f.dots) break; g += `<circle class="${onF}" cx="${cols > 1 ? cx - area / 2 + step * ci : cx}" cy="${rows > 1 ? cy - area / 2 + stepY * ri : cy}" r="${dr}"/>`; }
    }
    if (f.arrow) {
      const deg = { kanan: 0, 'kanan-bawah': 45, bawah: 90, 'kiri-bawah': 135, kiri: 180, 'kiri-atas': 225, atas: 270, 'kanan-atas': 315 }[f.arrow] ?? 0, len = r * 0.7, hd = len * 0.3;
      g += `<g class="${on}" stroke-width="4.5" transform="rotate(${deg} 50 50)"><line x1="${cx - len / 2}" y1="${cy}" x2="${cx + len / 2}" y2="${cy}"/><line x1="${cx + len / 2}" y1="${cy}" x2="${cx + len / 2 - hd}" y2="${cy - hd * 0.7}"/><line x1="${cx + len / 2}" y1="${cy}" x2="${cx + len / 2 - hd}" y2="${cy + hd * 0.7}"/></g>`;
    }
  }
  return `<svg class="figsvg" viewBox="0 0 100 100" role="img" aria-label="${esc(label || 'Gambar')}">${g}</svg>`;
}
function figuralStemHTML(fs) {
  let h = fs.intro ? `<p class="stem-p">${esc(fs.intro)}</p>` : '';
  if (fs.matrix) {
    h += `<div class="matrix" role="img" aria-label="Matriks tiga kali tiga, sel terakhir kosong">${fs.figs.map(([l, f]) => `<div class="fig">${figureSVG(f, 'Gambar ' + l)}</div>`).join('')}<div class="fig qbox">?</div></div>`;
  } else if (fs.figs.length) {
    const qbox = /\?|Gambar 5/.test(fs.intro + fs.question);
    h += `<div class="figrow">${fs.figs.map(([l, f]) => `<figure><div class="fig">${figureSVG(f, 'Gambar ' + l)}</div><figcaption>${esc(l)}</figcaption></figure>`).join('')}${qbox ? '<figure><div class="fig qbox">?</div><figcaption>?</figcaption></figure>' : ''}</div>`;
  }
  if (fs.question) h += `<p class="stem-p">${esc(fs.question)}</p>`;
  return h;
}
/** Stem lengkap: figural digambar, baris angka TIU monospace. */
function stemHTML(q) {
  if (q.g === 'figural') { const fs = parseFiguralStem(q.q); if (fs) return figuralStemHTML(fs); }
  return q.q.split('\n').map((l) => {
    if (!l.trim()) return '<div class="gap"></div>';
    if (q.s === 'TIU' && isNumericLine(l.trim())) return `<p class="stem-num">${mathHTML(l.trim())}</p>`;
    return `<p class="stem-p">${textHTML(q, l)}</p>`;
  }).join('');
}
function optionHTML(q, text) {
  if (q.g === 'figural') { const f = parseFigure(text); if (f) return `<div class="fig opt-fig">${figureSVG(f, 'Opsi gambar')}</div>`; }
  if (q.s === 'TIU' && isNumericLine(text.trim())) return `<span class="opt-num">${mathHTML(text)}</span>`;
  return `<span>${textHTML(q, text)}</span>`;
}
/** Pembahasan: TIU per langkah bernomor + trik cepat; TWK/TKP satu paragraf. */
function explanationHTML(q) {
  if (!q.e) return '';
  const tiu = q.s === 'TIU', steps = tiu ? q.e.trim().split(/(?<=[.!?])\s+(?=[A-Z0-9(])/).filter(Boolean) : [q.e];
  let h = `<div class="expl"><h4>${q.s === 'TKP' ? 'Pola yang dinilai' : 'Pembahasan'}</h4>`;
  if (tiu && steps.length > 1) h += `<ol class="steps">${steps.map((s) => `<li>${mathHTML(s)}</li>`).join('')}</ol>`;
  else h += `<p>${tiu ? mathHTML(steps[0]) : esc(q.e)}</p>`;
  const tr = tiu ? TRICKS[q.t] : null;
  if (tr) h += `<div class="trick"><b>Trik cepat</b><ul>${tr.map((t) => `<li>${mathHTML(t)}</li>`).join('')}</ul></div>`;
  if (q.src) h += `<p class="src">Sumber: ${esc(q.src)}</p>`;
  return h + '</div>';
}

// ---------- Materi (ui/components/Markdown.kt) ----------
function inlineMd(src) {
  // Tebal, miring, kode; teks lain lewat mathHTML (pecahan bersusun, nomor peraturan tetap).
  let out = '';
  const re = /(\*\*([^*]+)\*\*|`([^`]+)`|(?<![*\w])\*([^*\n]+)\*(?![*\w]))/g;
  let i = 0, m;
  while ((m = re.exec(src))) {
    out += mathHTML(src.slice(i, m.index));
    if (m[2] !== undefined) out += `<strong>${mathHTML(m[2])}</strong>`;
    else if (m[3] !== undefined) out += `<code>${esc(m[3])}</code>`;
    else out += `<em>${mathHTML(m[4])}</em>`;
    i = m.index + m[0].length;
  }
  return out + mathHTML(src.slice(i));
}
function markdownHTML(md) {
  const lines = md.split('\n'), out = [];
  let i = 0, para = [];
  const flush = () => {
    const t = para.join(' ').trim(); para = [];
    if (!t) return;
    const marks = [...t.matchAll(/(?:^|\s[·•]\s)([A-E])\.\s/g)];
    if (t.startsWith('A. ') && marks.length >= 3) {
      out.push('<ol class="md-opts">' + marks.map((m, k) => { const end = k + 1 < marks.length ? marks[k + 1].index : t.length; return `<li><b>${m[1]}</b><span>${inlineMd(t.slice(m.index + m[0].length, end).trim())}</span></li>`; }).join('') + '</ol>');
    } else out.push(`<p>${inlineMd(t)}</p>`);
  };
  while (i < lines.length) {
    const line = lines[i], t = line.trim();
    if (!t) { flush(); i++; }
    else if (t.startsWith('```')) { flush(); const buf = []; i++; while (i < lines.length && !lines[i].trim().startsWith('```')) buf.push(lines[i++]); i++; out.push(`<pre>${esc(buf.join('\n'))}</pre>`); }
    else if (t === '---' || t === '***') { flush(); out.push('<hr>'); i++; }
    else if (t.startsWith('#')) { flush(); const lv = Math.min(4, t.match(/^#+/)[0].length + 1); out.push(`<h${lv}>${inlineMd(t.replace(/^#+/, '').trim())}</h${lv}>`); i++; }
    else if (t.startsWith('>')) { flush(); const buf = []; while (i < lines.length && lines[i].trim().startsWith('>')) buf.push(lines[i++].trim().replace(/^>\s?/, '')); out.push(`<blockquote>${inlineMd(buf.join(' '))}</blockquote>`); }
    else if (t.startsWith('|')) {
      flush(); const rows = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) { const cells = lines[i].trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map((c) => c.trim()); if (!cells.every((c) => /^:?-+:?$/.test(c))) rows.push(cells); i++; }
      if (rows.length) out.push(`<div class="tw"><table class="stack"><thead><tr>${rows[0].map((c) => `<th>${inlineMd(c)}</th>`).join('')}</tr></thead><tbody>${rows.slice(1).map((r) => `<tr>${r.map((c) => `<td>${inlineMd(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`);
    } else if (/^(\s*)([-*]|\d+[.)])\s+/.test(line)) {
      flush(); const ordered = /^\s*\d+[.)]\s+/.test(line), items = [];
      while (i < lines.length) {
        const m = /^(\s*)([-*]|\d+[.)])\s+(.*)$/.exec(lines[i]);
        if (m && /\d/.test(m[2][0]) !== ordered) break;
        if (m) { items.push(m[3].trim()); i++; }
        else if (lines[i].startsWith('   ') && lines[i].trim() && items.length) { items[items.length - 1] += ' ' + lines[i].trim(); i++; }
        else break;
      }
      const tag = ordered ? 'ol' : 'ul';
      out.push(`<${tag}>${items.map((x) => `<li>${inlineMd(x)}</li>`).join('')}</${tag}>`);
    } else { para.push(t); i++; }
  }
  flush();
  return out.join('');
}

// ---------- Suara (disintesis, setara tools/make_sfx.py) ----------
const Sfx = {
  ctx: null,
  tone(freq, dur, start, amp, decay, soft) {
    const c = this.ctx, t0 = c.currentTime + start, o = c.createOscillator(), g = c.createGain();
    o.type = soft ? 'triangle' : 'sine'; o.frequency.setValueAtTime(freq, t0);
    if (soft) o.frequency.linearRampToValueAtTime(freq * 0.85, t0 + dur);
    g.gain.setValueAtTime(0.0001, t0); g.gain.linearRampToValueAtTime(amp, t0 + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    o.connect(g).connect(c.destination); o.start(t0); o.stop(t0 + dur + 0.02);
  },
  play(kind) {
    if (!Store.s.profil.sound) return;
    try {
      this.ctx = this.ctx || new (window.AudioContext || window.webkitAudioContext)();
      if (this.ctx.state === 'suspended') this.ctx.resume();
      if (kind === 'ok') { this.tone(784, 0.4, 0, 0.22, 7); this.tone(1047, 0.45, 0.09, 0.25, 6); }
      else if (kind === 'bad') { this.tone(233, 0.22, 0, 0.3, 8, true); this.tone(185, 0.3, 0.13, 0.3, 7, true); }
      else { [523, 659, 784].forEach((f, k) => this.tone(f, 0.5, k * 0.11, 0.2, 5)); this.tone(1047, 0.9, 0.33, 0.25, 3); }
    } catch (e) { /* audio tidak tersedia */ }
  }
};

// ---------- Penyimpanan: akun Claude (db) dengan cadangan browser ----------
const LS_KEY = 'siapskd.v1';
const Store = {
  s: null, db: null, uid: null, ready: false, timers: {}, onSync: null,
  blank() {
    return {
      profil: { cat: 'UMUM', exam: '', timer: true, sound: true, netra: false, u: 0 },
      prog: { xp: 0, xpDay: '', xpToday: 0, done: [], days: [], tags: {}, rev: {}, seen: { TRYOUT: [], DAILY: [], PRACTICE: [], LESSON: [] }, read: [], dailyDone: '', u: 0 },
      aktif: { tryout: null, quiz: null, u: 0 },
      tryouts: []
    };
  },
  load() {
    this.s = this.blank();
    try { const raw = localStorage.getItem(LS_KEY); if (raw) { const v = JSON.parse(raw); for (const k of Object.keys(this.s)) if (v[k]) this.s[k] = k === 'tryouts' ? v[k] : Object.assign(this.s[k], v[k]); } } catch (e) { /* tanpa penyimpanan browser */ }
  },
  saveLocal() { try { localStorage.setItem(LS_KEY, JSON.stringify(this.s)); } catch (e) { /* penuh atau diblokir */ } },
  /** Tandai bagian berubah: simpan ke browser sekarang, ke akun setelah jeda singkat (satu penulisan per dokumen). */
  touch(part) {
    if (part !== 'tryouts') this.s[part].u = Date.now();
    this.saveLocal();
    if (!this.ready || !this.db) return;
    clearTimeout(this.timers[part]);
    this.timers[part] = setTimeout(() => this.push(part), 1200);
  },
  async push(part, tryout) {
    try {
      if (part === 'tryouts' && tryout) await this.db.doc(`data/users/${this.uid}/lists/tryout/${tryout.id}`).set(JSON.parse(JSON.stringify(tryout)));
      else if (part !== 'tryouts') await this.db.doc(`data/users/${this.uid}/${part}`).set(JSON.parse(JSON.stringify(this.s[part])));
    } catch (e) { console.warn('Gagal menyimpan ke akun', e); }
  },
  saveTryout(t) {
    const i = this.s.tryouts.findIndex((x) => x.id === t.id);
    if (i >= 0) this.s.tryouts[i] = t; else this.s.tryouts.push(t);
    this.saveLocal();
    if (this.ready && this.db) this.push('tryouts', t);
  },
  /** Sambung ke akun: baca dulu, ambil yang lebih baru, baru setelah itu boleh menulis. */
  async connect() {
    try {
      if (!window.claude || !window.claude.use) return;
      const [db, user] = await Promise.all([window.claude.use('db'), window.claude.use('user')]);
      if (!db || !user) return;
      const uid = await user.id();
      if (!uid) return;
      this.db = db; this.uid = uid;
      const base = `data/users/${uid}/`;
      const parts = ['profil', 'prog', 'aktif'];
      const snaps = await Promise.all(parts.map((p) => db.doc(base + p).get()));
      const list = await db.collection(base + 'lists/tryout').get();
      if (snaps.some((s) => s.metadata && s.metadata.fromCache) || (list.metadata && list.metadata.fromCache)) { setTimeout(() => this.connect(), 15000); return; }
      let changed = false;
      parts.forEach((p, k) => {
        const snap = snaps[k];
        if (snap.exists) { const v = snap.data(); if ((v.u || 0) > (this.s[p].u || 0)) { this.s[p] = Object.assign(this.blank()[p], JSON.parse(JSON.stringify(v))); changed = true; } }
      });
      const remote = list.docs.map((d) => d.data());
      const ids = new Set(this.s.tryouts.map((t) => t.id));
      remote.forEach((t) => { if (!ids.has(t.id)) { this.s.tryouts.push(JSON.parse(JSON.stringify(t))); changed = true; } });
      this.s.tryouts.sort((a, b) => a.at - b.at);
      this.ready = true;
      this.saveLocal();
      // Yang lebih baru di browser dikirim ke akun.
      parts.forEach((p, k) => { const snap = snaps[k]; const ru = snap.exists ? (snap.data().u || 0) : -1; if ((this.s[p].u || 0) > ru && this.s[p].u) this.push(p); });
      const rids = new Set(remote.map((t) => t.id));
      this.s.tryouts.filter((t) => !rids.has(t.id)).forEach((t) => this.push('tryouts', t));
      if (this.onSync) this.onSync(changed);
    } catch (e) { console.warn('Akun tidak tersambung, progres disimpan di browser', e); }
  }
};

// ---------- Statistik setelah sesi selesai (data/SessionRepository.kt) ----------
function recordResults(items, answers, type) {
  const p = Store.s.prog, now = Date.now();
  for (const q of items) {
    const a = answers[q.id] || {};
    const st = p.tags[q.t] || (p.tags[q.t] = { a: 0, s: 0, m: 0, ms: 0 });
    st.a++; st.s += a.score || 0; st.m += q.max; st.ms += a.ms || 0;
    const weak = (a.score || 0) < (q.s === 'TKP' ? 4 : 5), cur = p.rev[q.id];
    if (weak) { if (!cur) p.rev[q.id] = [now + DAY, 1]; }
    else if (cur) { const next = cur[1] === 1 ? 3 : cur[1] === 3 ? 7 : 0; if (next) p.rev[q.id] = [now + next * DAY, next]; else delete p.rev[q.id]; }
  }
  const seen = new Set(p.seen[type] || []);
  items.forEach((q) => seen.add(q.id));
  p.seen[type] = [...seen];
  if (!p.days.includes(today())) p.days.push(today());
  if (p.days.length > 400) p.days = p.days.slice(-400);
  Store.touch('prog');
}
function addXp(n, lessonId) {
  const p = Store.s.prog, d = today();
  if (p.xpDay !== d) { p.xpDay = d; p.xpToday = 0; }
  p.xp += n; p.xpToday += n;
  if (lessonId && !p.done.includes(lessonId)) p.done.push(lessonId);
  Store.touch('prog');
}
const dueReview = () => Object.entries(Store.s.prog.rev).filter(([id, v]) => v[0] <= Date.now() && DATA.byId.has(id)).map(([id]) => id);
