/* Siap SKD versi web: layar dan interaksi. Bergantung pada core.js. */
'use strict';

const view = () => $('#view');
let UI = { sub: 'TWK', latSub: 'TIU', latSel: new Set(), latN: 20, revFilter: 'semua' };
try { UI.sub = localStorage.getItem('siapskd.sub') || 'TWK'; } catch (e) { /* tanpa penyimpanan */ }
const icon = {
  fire: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2c1 4 4 5 4 9a4 4 0 0 1-8 0c0-2 1-3 1-3s1 2 2 2c0-3-1-5 1-8z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
  bolt: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7z" fill="currentColor"/></svg>',
  check: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12l5 5L20 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  x: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/></svg>',
  star: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.3l-5.9 3.2 1.2-6.5L2.5 9.4l6.6-.9z" fill="currentColor"/></svg>',
  lock: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M8 11V8a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2.2"/></svg>',
  book: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
  grid: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
  flag: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 21V4h11l-2 4 2 4H5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'
};
const subChip = (st) => `<span class="chip s-${st}">${st}</span>`;
const pill = (str) => `<span class="pill p-${str}">${STRENGTH_LABEL[str]}</span>`;

// ---------- Dialog di dalam halaman ----------
function dialog(title, body, buttons) {
  const d = $('#dlg');
  d.innerHTML = `<div class="dlg-box" role="dialog" aria-modal="true" aria-labelledby="dlg-t"><h3 id="dlg-t">${esc(title)}</h3><p>${esc(body)}</p><div class="dlg-act">${buttons.map((b, i) => `<button class="btn ${b.kind || 'ghost'}" data-dlg="${i}">${esc(b.label)}</button>`).join('')}</div></div>`;
  d.hidden = false;
  d.onclick = (ev) => { const i = ev.target.closest('[data-dlg]')?.dataset.dlg; if (i === undefined && ev.target !== d) return; d.hidden = true; d.innerHTML = ''; if (i !== undefined && buttons[i].act) buttons[i].act(); };
  d.querySelector('[data-dlg]')?.focus();
}

// ---------- Navigasi ----------
const NAV = [['beranda', 'Beranda'], ['belajar', 'Belajar'], ['latihan', 'Latihan'], ['tryout', 'Tryout'], ['materi', 'Materi'], ['progres', 'Progres']];
function go(hash) { if (location.hash === '#' + hash) route(); else location.hash = hash; }
function setFocusMode(on) { document.body.classList.toggle('focus', on); }
function route() {
  const h = decodeURIComponent(location.hash.slice(1)) || 'beranda';
  clearInterval(TO.tick);
  if (h !== 'sesi') stopTimer();
  setFocusMode(h === 'sesi' || h === 'tryout-jalan');
  const top = h.split('-')[0];
  document.querySelectorAll('[data-nav]').forEach((a) => a.setAttribute('aria-current', a.dataset.nav === top ? 'page' : 'false'));
  renderStats();
  if (h === 'beranda') renderHome();
  else if (h === 'belajar') renderPath();
  else if (h === 'latihan') renderLatihan();
  else if (h === 'tryout') renderTryoutStart();
  else if (h === 'tryout-jalan') renderTryoutRun();
  else if (h.startsWith('hasil-')) renderResult(h.slice(6));
  else if (h.startsWith('ulas-')) { const m = /^ulas-(.+)-(\d+)$/.exec(h); if (m) renderReview(m[1], +m[2]); else go('progres'); }
  else if (h === 'materi') renderMateriList();
  else if (h.startsWith('materi-')) renderMateriPage(h.slice(7));
  else if (h === 'progres') renderProgres();
  else if (h === 'pengaturan') renderSettings();
  else if (h === 'sesi') { if (P) renderPlayer(); else go('beranda'); }
  else go('beranda');
  if (h !== 'sesi' && h !== 'tryout-jalan') window.scrollTo(0, 0);
  // Sesi baru dibuka dari halaman yang sudah digulir: mulai dari atas.
  if (h === 'sesi' && P && P.fresh) { P.fresh = false; window.scrollTo(0, 0); }
}
function renderStats() {
  const p = Store.s.prog;
  $('#st-streak').textContent = streakOf(p.days);
  $('#st-xp').textContent = p.xp;
}

// ---------- Beranda ----------
function nextLesson() {
  const done = new Set(Store.s.prog.done);
  const units = PATH.filter((u) => u.s === UI.sub);
  const started = units.find((u) => u.lessons.some((l) => done.has(l.id)) && u.lessons.some((l) => !done.has(l.id)));
  const u = started || units.find((u) => u.lessons.some((l) => !done.has(l.id)));
  if (!u) return null;
  return { u, l: u.lessons.find((l) => !done.has(l.id)) };
}
function weakTags() {
  return Object.entries(Store.s.prog.tags).filter(([t, st]) => ['LEMAH', 'SEDANG'].includes(strength(st)) && DATA.byTag.has(t)).sort((a, b) => a[1].s / a[1].m - b[1].s / b[1].m).map(([t]) => t);
}
function renderHome() {
  const pr = Store.s.profil, p = Store.s.prog, last = Store.s.tryouts[Store.s.tryouts.length - 1];
  const days = pr.exam ? Math.ceil((new Date(pr.exam + 'T00:00') - new Date(today() + 'T00:00')) / DAY) : null;
  const head = days === null ? 'Siap menghadapi SKD' : days < 0 ? 'SKD sudah lewat' : days === 0 ? 'SKD hari ini' : `${days} hari menuju SKD`;
  const nl = nextLesson(), dailyDone = p.dailyDone === today(), due = dueReview().length;
  const runQuiz = Store.s.aktif.quiz, runTo = Store.s.aktif.tryout;
  const recs = weakTags().slice(0, 3);
  let h = `<section class="band"><div class="wrap"><p class="kick">Siap SKD · CPNS 2026</p><h1>${esc(head)}</h1>
  <p class="lead">Kisi-kisi KepmenPANRB 674/2026 · ${DATA.Q.length.toLocaleString('id-ID')} soal · ${DATA.pages.length} halaman materi.${pr.exam ? '' : ' <a href="#pengaturan">Isi tanggal ujian</a> untuk hitung mundur.'}</p></div></section>
  <div class="wrap cards">`;
  if (nl) h += `<button class="card hero-card s-bg-${nl.u.s}" data-act="lesson" data-tag="${esc(nl.u.tag)}" data-i="${nl.l.index}"><span class="kick">Lanjut belajar · ${nl.u.s}</span><b>${esc(nl.u.title)}</b><span>Pelajaran ${nl.l.index + 1} dari ${nl.u.lessons.length} · ${nl.l.ids.length} soal</span><span class="go">Mulai</span></button>`;
  h += `<div class="grid2">
    <button class="card" data-act="daily"><span class="kick">${dailyDone ? 'Selesai hari ini' : runQuiz && runQuiz.type === 'DAILY' ? 'Sedang berjalan' : 'Kuis hari ini'}</span><b>${dailyDone ? 'Kuis hari ini selesai' : 'Kuis harian 15 soal'}</b><span>${dailyDone ? (due ? due + ' soal menunggu diulang.' : 'Streak aman. Lanjut ke jalur belajar.') : '4 TWK, 5 TIU, 6 TKP, fokus materi lemahmu.'}</span></button>
    <button class="card" data-act="tryout-open"><span class="kick">${runTo ? 'Sedang berjalan' : 'Simulasi CAT'}</span><b>${runTo ? 'Lanjutkan tryout' : 'Tryout CAT'}</b><span>${runTo ? 'Timer tetap berjalan.' : `110 soal, ${Store.s.profil.netra ? 130 : 100} menit, skor per subtes.`}</span></button>
  </div>`;
  if (runQuiz && runQuiz.type !== 'DAILY') h += `<button class="card" data-act="resume-quiz"><span class="kick">Belum selesai</span><b>${esc(runQuiz.title)}</b><span>${Object.keys(runQuiz.answers).length} dari ${runQuiz.ids.length} soal sudah dijawab.</span></button>`;
  h += lastTryoutPanel(last);
  h += `<h2 class="sec">Disarankan untukmu</h2>`;
  if (!recs.length) h += `<p class="muted">${Store.s.tryouts.length ? 'Belum ada materi lemah yang terdeteksi.' : 'Kerjakan kuis harian atau tryout pertama. Setelah itu, materi yang paling lemah muncul di sini.'}</p>`;
  else h += `<div class="list">${recs.map((t) => { const st = p.tags[t], q = DATA.byTag.get(t)[0], page = DATA.pages.find((pg) => pg.tags.includes(t)); return `<a class="row" href="#${page ? 'materi-' + esc(page.id) : 'latihan'}">${subChip(q.s)}<span class="grow"><b>${esc(tagLabel(t))}</b><small>${q.s === 'TKP' ? 'Rata-rata ' + fmt1(st.s / st.a) + ' dari 5' : 'Akurasi ' + Math.round(st.s / st.m * 100) + '%'} · ${Math.round(st.ms / st.a / 1000)} detik per soal</small></span>${pill(strength(st))}</a>`; }).join('')}</div>`;
  view().innerHTML = h + '</div>';
}
function lastTryoutPanel(t) {
  if (!t) return `<div class="panel"><p class="kick">Tryout terakhir</p><p class="muted">Belum ada. Hasil tryout pertamamu tampil di sini, per subtes terhadap passing grade.</p></div>`;
  return `<a class="panel link" href="#hasil-${esc(t.id)}"><p class="kick">Tryout terakhir · ${esc(t.title)}</p><div class="sub3">${SUBS.map((st) => { const r = t.score.per[st]; return `<div><span class="s-txt s-${st}">${st}</span><b class="num">${r.score}</b>${bar(r.score, r.max, r.pg, st)}<small class="${r.pass ? 'ok' : 'bad'}">${r.pg == null ? 'PG kumulatif' : r.pass ? 'Lolos · PG ' + r.pg : 'Kurang ' + (r.pg - r.score) + ' · PG ' + r.pg}</small></div>`; }).join('')}</div><p class="banner ${t.score.passAll ? 'ok' : 'bad'}">${t.score.passAll ? 'Lolos SKD dengan total ' + t.score.total + '.' : 'Belum lolos SKD. Total ' + t.score.total + '. Ketuk untuk lihat subtes yang kurang.'}</p></a>`;
}
const bar = (score, max, pg, st) => `<span class="bar"><span class="fill s-bg-${st}" style="width:${Math.min(100, score / max * 100)}%"></span>${pg != null ? `<span class="pgm" style="left:${pg / max * 100}%"></span>` : ''}</span>`;

// ---------- Belajar: jalur ----------
const ZIG = [0, 56, 72, 56, 0, -56, -72, -56];
function renderPath() {
  const done = new Set(Store.s.prog.done), units = PATH.filter((u) => u.s === UI.sub);
  const rows = units.map((u, k) => {
    let open = false;
    const nodes = u.lessons.map((l) => (done.has(l.id) ? 'done' : (!open && (open = true)) ? 'open' : 'lock'));
    return { u, k, nodes, n: nodes.filter((x) => x === 'done').length };
  });
  let focus = rows.findIndex((r) => r.n > 0 && r.n < r.nodes.length);
  if (focus < 0) focus = rows.findIndex((r) => r.n < r.nodes.length);
  const p = Store.s.prog;
  let h = `<div class="wrap narrow"><div class="pathhead"><div><h1>Belajar</h1><p class="muted">${p.xpDay === today() && p.xpToday ? 'Hari ini +' + p.xpToday + ' XP' : 'Satu pelajaran sehari menjaga streak'}</p></div></div>
  <div class="seg" role="tablist" aria-label="Pilih subtes">${SUBS.map((st) => `<button role="tab" aria-selected="${st === UI.sub}" class="s-${st}" data-act="sub" data-sub="${st}">${st}</button>`).join('')}</div>`;
  for (const r of rows) {
    const focused = r.k === focus, page = DATA.pages.find((pg) => pg.tags.includes(r.u.tag)), complete = r.n === r.nodes.length;
    h += `<section class="unit" id="u-${esc(r.u.tag)}"><div class="unithead ${focused ? 'on s-bg-' + r.u.s : ''}"><div class="grow"><small>UNIT ${r.k + 1}</small><b>${esc(r.u.title)}</b><span>${complete ? 'Semua ' + r.nodes.length + ' pelajaran selesai' : r.n + ' dari ' + r.nodes.length + ' pelajaran selesai'}</span></div>
      ${page ? `<a class="hbtn" href="#materi-${esc(page.id)}">${icon.book}Materi</a>` : ''}${complete ? `<button class="hbtn" data-act="lesson" data-tag="${esc(r.u.tag)}" data-i="-1">Acak</button>` : ''}</div><div class="nodes">`;
    r.nodes.forEach((st, i) => {
      const cur = focused && st === 'open', l = r.u.lessons[i];
      h += `<div class="nodewrap" style="transform:translateX(${ZIG[i % 8]}px)">${cur ? '<span class="bubble">MULAI</span>' : ''}<button class="node ${st} ${cur ? 'cur' : ''} s-${r.u.s}" data-act="${st === 'lock' ? 'locked' : 'lesson'}" data-tag="${esc(r.u.tag)}" data-i="${i}" aria-label="Pelajaran ${i + 1}, ${st === 'done' ? 'selesai, ketuk untuk mengulang' : st === 'open' ? 'ketuk untuk mulai' : 'terkunci'}">${st === 'done' ? icon.check : st === 'open' ? icon.star : icon.lock}</button>${cur ? `<small>Pelajaran ${i + 1} · ${l.ids.length} soal</small>` : ''}</div>`;
    });
    h += '</div></section>';
  }
  view().innerHTML = h + '</div>';
  if (focus >= 0) { const el = document.getElementById('u-' + rows[focus].u.tag); if (el && focus > 0) el.scrollIntoView({ block: 'start' }); }
}

// ---------- Latihan ----------
function renderLatihan() {
  const p = Store.s.prog, due = dueReview().length, dailyDone = p.dailyDone === today();
  const tags = [...DATA.byTag.keys()].filter((t) => DATA.byTag.get(t)[0].s === UI.latSub).sort((a, b) => (PATH_ORDER.indexOf(a) - PATH_ORDER.indexOf(b)));
  const groups = new Map();
  tags.forEach((t) => { const g = DATA.byTag.get(t)[0].g; if (!groups.has(g)) groups.set(g, []); groups.get(g).push(t); });
  const avail = [...UI.latSel].reduce((a, t) => a + (DATA.byTag.get(t)?.length || 0), 0);
  let h = `<div class="wrap narrow"><h1>Latihan</h1><div class="grid2">
    <button class="card" data-act="daily"><span class="kick">${dailyDone ? 'Selesai hari ini' : 'Sekali sehari'}</span><b>Kuis harian</b><span>15 soal, 70% dari materi lemahmu.${Store.s.profil.timer ? ' 60 detik per soal.' : ''}</span></button>
    <button class="card" data-act="review" ${due ? '' : 'disabled'}><span class="kick">Pengulangan</span><b>${due} soal jatuh tempo</b><span>Soal yang salah muncul lagi setelah 1, 3, lalu 7 hari.</span></button></div>
  <h2 class="sec">Latihan per materi</h2><div class="seg" role="tablist">${SUBS.map((st) => `<button role="tab" aria-selected="${st === UI.latSub}" class="s-${st}" data-act="latsub" data-sub="${st}">${st}</button>`).join('')}</div>`;
  for (const [g, ts] of groups) {
    h += `<p class="glabel s-txt s-${UI.latSub}">${esc(tagLabel(g))}</p><div class="list">${ts.map((t) => { const st = p.tags[t]; return `<label class="row check"><input type="checkbox" data-act="latsel" data-tag="${esc(t)}" ${UI.latSel.has(t) ? 'checked' : ''}><span class="grow"><b>${esc(tagLabel(t))}</b><small>${DATA.byTag.get(t).length} soal</small></span>${pill(strength(st))}</label>`; }).join('')}</div>`;
  }
  h += `<div class="startbar"><label>Jumlah soal <select data-act="latn">${[10, 20, 30].map((n) => `<option ${n === UI.latN ? 'selected' : ''}>${n}</option>`).join('')}</select></label><button class="btn primary" data-act="practice" ${UI.latSel.size ? '' : 'disabled'}>${UI.latSel.size ? 'Mulai latihan (' + Math.min(avail, UI.latN) + ' soal)' : 'Pilih materi dulu'}</button></div></div>`;
  view().innerHTML = h;
}

// ---------- Pemutar soal (ui/belajar/LessonViewModel.kt) ----------
let P = null;
function openPlayer(cfg) {
  const items = cfg.items.filter(Boolean);
  if (!items.length) { dialog('Belum ada soal', 'Tidak ada soal untuk sesi ini.', [{ label: 'Tutup', kind: 'primary' }]); return; }
  const prior = cfg.answers || {}, toAsk = items.filter((q) => !prior[q.id]);
  let firstOk = 0, priorBad = 0;
  items.forEach((q) => { if (prior[q.id]) { if (isCorrect(q, prior[q.id].score)) firstOk++; else priorBad++; } });
  P = {
    ...cfg, items, total: items.length, queue: toAsk.map((q, i) => exerciseFor(q, i)), pos: 0, asked: toAsk.length, cleared: 0, mistakes: 0, retries: {},
    answers: { ...prior }, firstOk, priorBad, combo: 0, startedAt: Date.now(), shownAt: Date.now(),
    perQ: cfg.timed && Store.s.profil.timer ? 60 : 0, left: 0, fresh: true, choice: null, judge: null, typed: '', checked: false, out: null, repeat: false, timedOut: false, summary: null
  };
  if (!P.queue.length) finishPlayer(); else { go('sesi'); startTimer(); }
}
const progress = () => (P.total ? (P.total - P.asked + P.cleared) / P.total : 1);
const curEx = () => P.queue[P.pos];
const canCheck = () => { const e = curEx(); if (!e || P.checked) return false; return e.kind === 'tf' ? P.judge !== null : e.kind === 'type' ? parseNumber(P.typed) !== null : P.choice !== null; };
function startTimer() { stopTimer(); if (!P || !P.perQ) return; P.left = P.perQ; P.timer = setInterval(() => { P.left--; const el = $('#p-timer'); if (el) { el.textContent = '0:' + String(Math.max(0, P.left)).padStart(2, '0'); el.classList.toggle('low', P.left <= 10); } if (P.left <= 0) { stopTimer(); resolve({ correct: false, key: null, score: 0 }, true); } }, 1000); }
function stopTimer() { if (P && P.timer) { clearInterval(P.timer); P.timer = null; } }
function promptOf(e) { return e.kind === 'choice' ? (e.q.s === 'TKP' ? 'Pilih respons paling tepat' : 'Pilih jawaban yang tepat') : e.kind === 'tf' ? 'Benar atau salah?' : e.kind === 'type' ? 'Ketik jawabanmu' : 'Mana respons yang lebih tepat?'; }
function renderPlayer() {
  if (P.summary) return renderSummary();
  const e = curEx(), q = e.q, o = P.out;
  let body = stemHTML(q);
  if (e.kind === 'choice') {
    body += `<div class="opts">${q.o.map(([k, t, sc, rat]) => {
      const isKey = sc === q.max, mine = k === P.choice;
      const tone = !P.checked ? (mine ? 'sel' : '') : isKey ? 'pass' : mine && o.correct ? 'warn' : mine ? 'fail' : 'mute';
      return `<button class="opt ${tone}" data-act="choose" data-k="${k}" ${P.checked ? 'disabled' : ''} aria-pressed="${mine}"><span class="lt">${P.checked && q.s === 'TKP' ? sc : k}</span><span class="ot">${optionHTML(q, t)}${P.checked && rat && (q.s === 'TKP' || isKey || mine) ? `<small>${esc(rat)}</small>` : ''}</span></button>`;
    }).join('')}</div>`;
  } else if (e.kind === 'tf') {
    body += `<div class="offered s-tint-${q.s}"><small>Jawaban yang ditawarkan</small>${optionHTML(q, e.shown[1])}</div><p class="muted">Apakah ini jawaban yang tepat?</p><div class="tfrow">${[[true, 'Benar'], [false, 'Salah']].map(([v, l]) => {
      const mine = P.judge === v, right = v === (e.shown[2] === q.max);
      const tone = !P.checked ? (mine ? 'sel' : '') : right ? 'pass' : mine ? 'fail' : 'mute';
      return `<button class="chunky ${tone}" data-act="judge" data-v="${v}" ${P.checked ? 'disabled' : ''} aria-pressed="${mine}">${v ? icon.check : icon.x}${l}</button>`;
    }).join('')}</div>`;
  } else if (e.kind === 'type') {
    const tone = !P.checked ? 'sel' : o.correct ? 'pass' : 'fail';
    body += `<div class="answer ${tone}" aria-live="polite"><span>Jawaban</span><b>${e.num.prefix ? `<i>${esc(e.num.prefix)}</i> ` : ''}${esc(P.typed) || '<em>…</em>'}${e.num.suffix ? ` <i>${esc(e.num.suffix)}</i>` : ''}</b></div>
      <div class="pad">${['1', '2', '3', '4', '5', '6', '7', '8', '9', ',', '0', '⌫'].map((k) => `<button data-act="key" data-k="${k}" ${P.checked ? 'disabled' : ''} aria-label="${k === '⌫' ? 'Hapus satu angka' : k === ',' ? 'Koma' : k}">${k}</button>`).join('')}<button class="wide" data-act="key" data-k="-" ${P.checked ? 'disabled' : ''}>± tanda negatif</button></div>`;
  } else {
    const better = Math.max(e.pair[0][2], e.pair[1][2]);
    body += `<div class="opts">${e.pair.map(([k, t, sc, rat], i) => {
      const mine = P.choice === k, tone = !P.checked ? (mine ? 'sel' : '') : sc === better ? 'pass' : mine ? 'fail' : 'mute';
      return `<button class="opt resp ${tone}" data-act="choose" data-k="${k}" ${P.checked ? 'disabled' : ''} aria-pressed="${mine}"><span class="rh"><b>RESPONS ${'AB'[i]}${P.checked && mine ? ' · PILIHANMU' : ''}</b>${P.checked ? `<span class="score">Skor ${sc}</span>` : ''}</span><span class="ot">${esc(t)}${P.checked && rat ? `<small>${esc(rat)}</small>` : ''}</span></button>`;
    }).join('')}</div>`;
  }
  if (P.checked) body += `<div id="explain">${explanationHTML(q)}</div>`;
  const pct = Math.round(progress() * 100);
  let foot;
  if (!P.checked) foot = `<div class="pfoot"><button class="btn big primary" data-act="check" ${canCheck() ? '' : 'disabled'}>PERIKSA</button></div>`;
  else {
    const tkp = q.s === 'TKP', partial = o.correct && tkp && o.score > 0 && o.score < q.max, key = keyOpt(q);
    const cls = partial ? 'warn' : o.correct ? 'pass' : 'fail';
    const title = P.timedOut ? 'Waktu habis' : partial ? 'Cukup baik' : o.correct ? (tkp ? 'Tepat!' : 'Benar!') : 'Kurang tepat';
    let detail = '';
    if (partial) detail = `Skor ${o.score}. Respons skor 5 ditandai hijau.`;
    else if (tkp && !o.correct) detail = `Skor ${o.score}. Respons terbaik ditandai hijau.`;
    else if (!o.correct && e.kind === 'type') detail = `Jawaban tepat: ${e.num.display}`;
    else if (!o.correct && e.kind === 'tf' && q.g !== 'figural') detail = `Jawaban tepat: ${key[1]}`;
    else if (P.timedOut) detail = 'Jawaban yang tepat ditandai hijau.';
    foot = `<div class="pfoot fb ${cls}" role="status"><div class="fbrow"><span class="fbi">${o.correct ? icon.check : icon.x}</span><div><b>${title}</b>${detail ? `<span>${textHTML(q, detail)}</span>` : ''}${P.repeat ? '<small>Soal ini muncul lagi di akhir pelajaran.</small>' : ''}</div></div><button class="btn big ${cls}" data-act="next">LANJUT</button></div>`;
  }
  view().innerHTML = `<div class="player"><div class="ptop"><button class="iconbtn" data-act="pclose" aria-label="Keluar">${icon.x}</button><div class="pbar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}"><span class="s-bg-${q.s}" style="width:${pct}%"></span></div>${P.perQ && !P.checked ? `<span id="p-timer" class="timer">0:${String(Math.max(0, P.left)).padStart(2, '0')}</span>` : P.combo >= 2 ? `<span class="combo">${icon.fire}${P.combo}</span>` : '<span class="combo"></span>'}</div>
    <div class="pbody"><p class="prompt s-txt s-${q.s}">${promptOf(e)}${P.pos >= P.asked ? ' <span class="again">Ulangi</span>' : ''}</p>${body}</div>${foot}</div>`;
  if (P.checked) { const ex = $('#explain'); if (ex) setTimeout(() => ex.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest' }), 80); }
}
function check() {
  const e = curEx(); if (!canCheck()) return;
  const r = e.kind === 'tf' ? P.judge : e.kind === 'type' ? P.typed : P.choice;
  resolve(evaluate(e, r), false);
}
function resolve(out, timedOut) {
  const e = curEx(); if (!e || P.checked) return;
  stopTimer();
  const q = e.q;
  if (!P.answers[q.id]) {
    if (out.correct) P.firstOk++;
    P.answers[q.id] = { key: out.key, score: out.score, ms: Math.max(1, Date.now() - P.shownAt) };
    if (P.resumeKey) { Store.s.aktif.quiz.answers = P.answers; Store.touch('aktif'); }
  }
  let repeat = false;
  if (out.correct) P.cleared++;
  else {
    P.mistakes++;
    const n = P.retries[q.id] || 0;
    if (n < 2) { P.retries[q.id] = n + 1; P.queue.push(retryOf(e)); repeat = true; } else P.cleared++;
  }
  Object.assign(P, { checked: true, out, repeat, timedOut, combo: out.correct ? P.combo + 1 : 0 });
  Sfx.play(out.correct ? 'ok' : 'bad');
  renderPlayer();
}
function nextEx() {
  if (!P.checked) return;
  P.pos++;
  if (P.pos >= P.queue.length) { finishPlayer(); return; }
  Object.assign(P, { checked: false, out: null, choice: null, judge: null, typed: '', repeat: false, timedOut: false, shownAt: Date.now() });
  startTimer(); renderPlayer(); window.scrollTo(0, 0);
}
function finishPlayer() {
  stopTimer();
  recordResults(P.items, P.answers, P.type);
  const perfect = P.mistakes === 0 && P.priorBad === 0, xp = 10 + (perfect ? 5 : 0);
  addXp(xp, P.lessonId);
  if (P.type === 'DAILY') { Store.s.prog.dailyDone = today(); Store.touch('prog'); }
  if (P.resumeKey) { Store.s.aktif.quiz = null; Store.touch('aktif'); }
  const acc = P.total ? Math.round(P.firstOk / P.total * 100) : 0;
  let breakdown = [];
  if (P.lessonId === undefined) {
    breakdown = SUBS.map((st) => { const qs = P.items.filter((q) => q.s === st); if (!qs.length) return null; const sc = qs.reduce((a, q) => a + (P.answers[q.id]?.score || 0), 0); return [st, st === 'TKP' ? 'rata-rata ' + fmt1(sc / qs.length) + ' dari 5' : qs.filter((q) => (P.answers[q.id]?.score || 0) === q.max).length + ' dari ' + qs.length + ' benar']; }).filter(Boolean);
  }
  P.summary = { xp, acc, sec: Math.round((Date.now() - P.startedAt) / 1000), rep: P.total - P.firstOk, breakdown, title: P.type === 'DAILY' ? 'Kuis hari ini selesai' : P.type !== 'LESSON' ? 'Latihan selesai' : acc === 100 ? 'Sempurna!' : 'Pelajaran selesai!' };
  Sfx.play('done');
  if (location.hash !== '#sesi') go('sesi'); else renderPlayer();
}
function renderSummary() {
  const s = P.summary, st = streakOf(Store.s.prog.days), sub = P.items[0].s;
  view().innerHTML = `<div class="player summary"><div class="pbody center"><div class="medal s-tint-${sub}"><span class="s-bg-${sub}">${icon.star}</span></div><h1>${esc(s.title)}</h1><p class="muted">${esc(P.title)}${P.subtitle ? ' · ' + esc(P.subtitle) : ''}</p>
    <div class="tiles"><div class="tile t-xp"><small>XP</small><b>+${s.xp}</b></div><div class="tile t-ok"><small>TEPAT</small><b>${s.acc}%</b></div><div class="tile t-time"><small>WAKTU</small><b>${clock(s.sec)}</b></div></div>
    ${s.breakdown.length ? `<div class="panel">${s.breakdown.map(([k, v]) => `<div class="brow"><span class="s-txt s-${k}">${k}</span><span>${v}</span></div>`).join('')}</div>` : ''}
    <p class="info warn">${icon.fire} ${st ? `Streak ${st} hari. Satu pelajaran sehari sudah cukup menjaganya.` : 'Selesaikan satu pelajaran tiap hari untuk membangun streak.'}</p>
    ${s.rep ? `<p class="info">${s.rep} soal salah di percobaan pertama masuk jadwal pengulangan di menu Latihan.</p>` : ''}</div>
    <div class="pfoot"><button class="btn big primary" data-act="pdone">LANJUT</button>${P.lessonId ? '<button class="btn ghost" data-act="prestart">Ulangi pelajaran ini</button>' : ''}</div></div>`;
}
function startLesson(tag, idx) {
  const u = PATH.find((x) => x.tag === tag); if (!u) return;
  if (idx >= 0) { const l = u.lessons[idx]; openPlayer({ type: 'LESSON', title: u.title, subtitle: `Pelajaran ${idx + 1} dari ${u.lessons.length}`, items: l.ids.map((id) => DATA.byId.get(id)), lessonId: l.id, back: 'belajar', tag, idx }); }
  else openPlayer({ type: 'LESSON', title: u.title, subtitle: 'Latihan acak', items: pick(DATA.byTag.get(tag), new Set(Store.s.prog.seen.LESSON), PER_LESSON), lessonId: null, back: 'belajar', tag, idx });
}
function startQuiz(type, title, items, timed) {
  Store.s.aktif.quiz = { type, title, ids: items.map((q) => q.id), answers: {}, timed, date: today() };
  Store.touch('aktif');
  resumeQuiz();
}
function resumeQuiz() {
  const a = Store.s.aktif.quiz; if (!a) return;
  openPlayer({ type: a.type, title: a.title, subtitle: a.ids.length + ' soal', items: a.ids.map((id) => DATA.byId.get(id)), answers: a.answers, timed: a.timed, resumeKey: true, back: a.type === 'DAILY' ? 'beranda' : 'latihan', lessonId: undefined });
}
function startDaily() {
  const a = Store.s.aktif.quiz;
  if (a && a.type === 'DAILY' && a.date === today()) return resumeQuiz();
  if (Store.s.prog.dailyDone === today()) { dialog('Kuis hari ini sudah selesai', 'Kuis harian bisa dikerjakan lagi besok. Sementara itu, lanjutkan jalur belajar atau latihan per materi.', [{ label: 'Ke jalur belajar', kind: 'primary', act: () => go('belajar') }, { label: 'Tutup' }]); return; }
  const seen = new Set([...Store.s.prog.seen.DAILY, ...Store.s.prog.seen.TRYOUT]);
  startQuiz('DAILY', 'Kuis hari ini', composeDaily(seen, weakTags()), true);
}

// ---------- Tryout CAT (ui/tryout/) ----------
const TO = { tick: null, grid: false };
function renderTryoutStart() {
  const a = Store.s.aktif.tryout;
  if (a) { go('tryout-jalan'); return; }
  const n = Store.s.tryouts.length + 1, pg = CFG.cat[Store.s.profil.cat];
  view().innerHTML = `<div class="wrap narrow"><h1>Tryout CAT ${String(n).padStart(2, '0')}</h1><p class="lead2">Simulasi SKD seperti CAT BKN: 110 soal berurutan TWK, TIU, lalu TKP, waktu ${Store.s.profil.netra ? 130 : 100} menit, tanpa pembahasan sampai selesai.</p>
    <div class="panel"><div class="brow"><span>TWK</span><span>30 soal · benar 5, salah 0</span></div><div class="brow"><span>TIU</span><span>35 soal · benar 5, salah 0</span></div><div class="brow"><span>TKP</span><span>45 soal · skor 1 sampai 5</span></div>
    <div class="brow"><span>Ambang batas</span><span>${pg.cum ? 'Kumulatif ' + pg.cum + ', TIU ' + pg.TIU : 'TWK ' + pg.TWK + ' · TIU ' + pg.TIU + ' · TKP ' + pg.TKP} (${esc(pg.label)})</span></div></div>
    <p class="muted">Timer tetap berjalan walau halaman ditutup. Jawaban tersimpan setiap kali kamu memilih.</p>
    <button class="btn big primary" data-act="tryout-start">Mulai tryout</button></div>`;
}
function startTryout() {
  const items = composeTryout(new Set(Store.s.prog.seen.TRYOUT));
  Store.s.aktif.tryout = { id: 't' + Date.now(), title: 'Tryout ' + String(Store.s.tryouts.length + 1).padStart(2, '0'), ids: items.map((q) => q.id), ans: {}, flag: {}, idx: 0, startedAt: Date.now(), dur: Store.s.profil.netra ? CFG.durNetra : CFG.dur, cat: Store.s.profil.cat };
  Store.touch('aktif');
  go('tryout-jalan');
}
const toLeft = (a) => a.dur - (Date.now() - a.startedAt) / 1000;
function renderTryoutRun() {
  clearInterval(TO.tick);
  const a = Store.s.aktif.tryout;
  if (!a) { go('tryout'); return; }
  if (toLeft(a) <= 0) { finishTryout(); return; }
  const q = DATA.byId.get(a.ids[a.idx]), sel = a.ans[q.id], n = a.ids.length;
  const answered = a.ids.filter((id) => a.ans[id]).length;
  let h = `<div class="cat"><div class="cattop"><div><small>${esc(a.title)} · Paket CAT</small><b>${subChip(q.s)} Soal ${a.idx + 1} / ${n}</b></div><div class="catclock"><small>SISA WAKTU</small><b id="to-clock">${clock(toLeft(a))}</b></div></div>
    <div class="pbar thin"><span class="s-bg-TWK" style="width:${answered / n * 100}%"></span></div>
    <div class="pbody">${stemHTML(q)}<div class="opts">${q.o.map(([k, t]) => `<button class="opt ${sel === k ? 'sel' : ''}" data-act="to-pick" data-k="${k}" aria-pressed="${sel === k}"><span class="lt">${k}</span><span class="ot">${optionHTML(q, t)}</span></button>`).join('')}</div>
    <button class="btn ghost flag ${a.flag[q.id] ? 'on' : ''}" data-act="to-flag" aria-pressed="${!!a.flag[q.id]}">${icon.flag}${a.flag[q.id] ? 'Ditandai ragu-ragu' : 'Tandai ragu-ragu'}</button></div>
    <div class="catnav"><button class="btn ghost" data-act="to-prev" ${a.idx ? '' : 'disabled'}>‹ Sebelumnya</button><button class="btn ghost sq" data-act="to-grid" aria-label="Daftar nomor soal">${icon.grid}</button>${a.idx < n - 1 ? '<button class="btn primary" data-act="to-next">Berikutnya ›</button>' : '<button class="btn ok" data-act="to-finish">Selesai</button>'}</div></div>`;
  if (TO.grid) {
    h += `<div class="sheet" role="dialog" aria-label="Daftar nomor soal"><div class="sheetbox"><div class="sheethead"><b>Navigasi soal</b><span>${answered} dijawab · ${Object.values(a.flag).filter(Boolean).length} ragu-ragu</span><button class="iconbtn" data-act="to-grid" aria-label="Tutup">${icon.x}</button></div>
      ${SUBS.map((st) => `<p class="glabel s-txt s-${st}">${st}</p><div class="nums">${a.ids.map((id, i) => [id, i]).filter(([id]) => DATA.byId.get(id).s === st).map(([id, i]) => `<button class="${a.ans[id] ? 'ans' : ''} ${a.flag[id] ? 'rg' : ''} ${i === a.idx ? 'cur' : ''}" data-act="to-go" data-i="${i}">${i + 1}</button>`).join('')}</div>`).join('')}
      <button class="btn big ok" data-act="to-finish">Selesai dan lihat skor</button></div></div>`;
  }
  view().innerHTML = h;
  TO.tick = setInterval(() => { const el = $('#to-clock'); const left = toLeft(a); if (el) el.textContent = clock(left); if (left <= 0) { clearInterval(TO.tick); finishTryout(); } }, 1000);
}
function finishTryout() {
  const a = Store.s.aktif.tryout; if (!a) return;
  clearInterval(TO.tick); TO.grid = false;
  const items = a.ids.map((id) => DATA.byId.get(id)).filter(Boolean);
  const score = scoreSkd(items, a.ans, a.cat);
  const answers = {}; items.forEach((q) => { answers[q.id] = { key: a.ans[q.id] || null, score: scoreFor(q, a.ans[q.id]), ms: 0 }; });
  recordResults(items, answers, 'TRYOUT');
  addXp(30);
  const rec = { id: a.id, title: a.title, at: Date.now(), used: Math.min(a.dur, Math.round((Date.now() - a.startedAt) / 1000)), cat: a.cat, ids: a.ids, ans: a.ans, flag: a.flag, score };
  Store.saveTryout(rec);
  Store.s.aktif.tryout = null; Store.touch('aktif');
  Sfx.play('done');
  go('hasil-' + rec.id);
}
function renderResult(id) {
  const t = Store.s.tryouts.find((x) => x.id === id); if (!t) { go('progres'); return; }
  const items = t.ids.map((x) => DATA.byId.get(x)).filter(Boolean), byTag = new Map();
  items.forEach((q) => { const r = byTag.get(q.t) || { s: q.s, n: 0, ok: 0, sc: 0 }; const sc = scoreFor(q, t.ans[q.id]); r.n++; r.sc += sc; if (sc === q.max) r.ok++; byTag.set(q.t, r); });
  const rows = [...byTag.entries()].sort((a, b) => (a[1].sc / (a[1].n * 5)) - (b[1].sc / (b[1].n * 5)));
  const filt = UI.revFilter, idxs = items.map((q, i) => i).filter((i) => { const q = items[i], sc = scoreFor(q, t.ans[q.id]); return filt === 'salah' ? !isCorrect(q, sc) : filt === 'ragu' ? t.flag[q.id] : true; });
  view().innerHTML = `<div class="wrap narrow"><p class="kick">${esc(t.title)} · ${new Date(t.at).toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })} · ${clock(t.used)} dipakai</p><h1>Total ${t.score.total} <small>dari 550</small></h1>
    <p class="banner ${t.score.passAll ? 'ok' : 'bad'}">${t.score.passAll ? 'Lolos ambang batas SKD (' + esc(CFG.cat[t.cat].label) + ').' : 'Belum lolos. Setiap subtes harus lolos sendiri-sendiri.'}</p>
    <div class="panel">${SUBS.map((st) => { const r = t.score.per[st]; const need = r.pg != null && !r.pass ? r.pg - r.score : 0; return `<div class="resrow"><div class="rh"><b class="s-txt s-${st}">${st}</b><span class="num">${r.score} / ${r.max}</span></div>${bar(r.score, r.max, r.pg, st)}<small class="${r.pass ? 'ok' : 'bad'}">${r.pg == null ? 'Dihitung kumulatif' : r.pass ? 'Lolos · ambang ' + r.pg : `Kurang ${need} poin, sekitar ${Math.ceil(need / (st === 'TKP' ? 2 : 5))} soal`} · ${r.answered} dari ${r.total} dijawab</small></div>`; }).join('')}</div>
    <h2 class="sec">Per materi</h2><div class="tw"><table class="stack"><thead><tr><th>Materi</th><th>Subtes</th><th>Hasil</th></tr></thead><tbody>${rows.map(([tg, r]) => `<tr><td>${esc(tagLabel(tg))}</td><td>${r.s}</td><td>${r.s === 'TKP' ? 'rata-rata ' + fmt1(r.sc / r.n) : r.ok + ' dari ' + r.n + ' benar'}</td></tr>`).join('')}</tbody></table></div>
    <h2 class="sec">Ulas soal</h2><div class="seg small">${[['semua', 'Semua'], ['salah', 'Salah'], ['ragu', 'Ragu-ragu']].map(([k, l]) => `<button aria-selected="${filt === k}" data-act="revfilter" data-f="${k}">${l}</button>`).join('')}</div>
    <div class="nums big">${idxs.map((i) => { const q = items[i], sc = scoreFor(q, t.ans[q.id]); return `<a class="${t.ans[q.id] == null ? 'empty' : isCorrect(q, sc) ? 'right' : 'wrong'}" href="#ulas-${esc(t.id)}-${i}" aria-label="Soal ${i + 1}">${i + 1}</a>`; }).join('') || '<p class="muted">Tidak ada soal untuk filter ini.</p>'}</div></div>`;
}
function renderReview(id, i) {
  const t = Store.s.tryouts.find((x) => x.id === id); if (!t) { go('progres'); return; }
  const q = DATA.byId.get(t.ids[i]); if (!q) { go('hasil-' + id); return; }
  const mine = t.ans[q.id];
  view().innerHTML = `<div class="wrap narrow"><p class="kick"><a href="#hasil-${esc(id)}">‹ ${esc(t.title)}</a> · Soal ${i + 1} dari ${t.ids.length} ${subChip(q.s)}</p>${stemHTML(q)}
    <div class="opts">${q.o.map(([k, tx, sc, rat]) => { const isKey = sc === q.max, me = k === mine; return `<div class="opt ${isKey ? 'pass' : me ? 'fail' : 'mute'}"><span class="lt">${q.s === 'TKP' ? sc : k}</span><span class="ot">${optionHTML(q, tx)}${me ? ' <span class="mine">Pilihanmu</span>' : ''}${rat ? `<small>${esc(rat)}</small>` : ''}</span></div>`; }).join('')}</div>
    ${mine == null ? '<p class="bad">Soal ini kosong, jadi dinilai 0.</p>' : ''}${explanationHTML(q)}
    <div class="catnav"><a class="btn ghost" href="#ulas-${esc(id)}-${Math.max(0, i - 1)}" ${i ? '' : 'aria-disabled="true"'}>‹ Sebelumnya</a><a class="btn ghost" href="#hasil-${esc(id)}">Daftar</a><a class="btn primary" href="#ulas-${esc(id)}-${Math.min(t.ids.length - 1, i + 1)}">Berikutnya ›</a></div></div>`;
}

// ---------- Materi ----------
function renderMateriList() {
  const read = new Set(Store.s.prog.read);
  let h = '<div class="wrap narrow"><h1>Materi</h1><p class="muted">Ringkasan kisi-kisi SKD 2026, contoh soal, dan trik. Ketuk halaman untuk membaca.</p>';
  for (const st of SUBS) {
    const pages = DATA.pages.filter((p) => p.subtest === st);
    h += `<h2 class="sec s-txt s-${st}">${st} · ${SUBNAME[st]}</h2><div class="list">${pages.map((p) => `<a class="row" href="#materi-${esc(p.id)}"><span class="grow"><b>${esc(p.title)}</b><small>${esc(tagLabel(p.group))} · ${p.readMinutes} menit baca</small></span>${read.has(p.id) ? `<span class="readmark" aria-label="Sudah dibaca">${icon.check}</span>` : ''}</a>`).join('')}</div>`;
  }
  view().innerHTML = h + '</div>';
}
function renderMateriPage(id) {
  const k = DATA.pages.findIndex((p) => p.id === id), p = DATA.pages[k];
  if (!p) { go('materi'); return; }
  const read = Store.s.prog.read.includes(p.id), prev = DATA.pages[k - 1], next = DATA.pages[k + 1];
  let fs = 1; try { fs = +localStorage.getItem('siapskd.fs') || 1; } catch (e) { /* bawaan */ }
  view().innerHTML = `<div class="wrap narrow"><p class="kick"><a href="#materi">‹ Materi</a> · ${p.subtest} · ${esc(tagLabel(p.group))}</p><div class="mhead"><h1>${esc(p.title)}</h1><div class="fsz"><button class="btn ghost sq" data-act="fs" data-d="-1" aria-label="Perkecil huruf">A−</button><button class="btn ghost sq" data-act="fs" data-d="1" aria-label="Perbesar huruf">A+</button></div></div>
    <article class="md" style="font-size:${fs}em">${markdownHTML(p.markdown)}</article>
    <div class="mfoot"><button class="btn ${read ? 'ok' : 'ghost'}" data-act="markread" data-id="${esc(p.id)}">${read ? icon.check + 'Sudah dibaca' : 'Tandai sudah dibaca'}</button>${p.tags.length ? `<button class="btn primary" data-act="pagepractice" data-id="${esc(p.id)}">Latihan 10 soal materi ini</button>` : ''}</div>
    <div class="catnav">${prev ? `<a class="btn ghost" href="#materi-${esc(prev.id)}">‹ ${esc(prev.title)}</a>` : '<span></span>'}${next ? `<a class="btn ghost" href="#materi-${esc(next.id)}">${esc(next.title)} ›</a>` : ''}</div></div>`;
}

// ---------- Progres ----------
function renderProgres() {
  const p = Store.s.prog, tos = Store.s.tryouts.slice().reverse();
  let h = `<div class="wrap narrow"><h1>Progres</h1><div class="tiles"><div class="tile t-time"><small>STREAK</small><b>${streakOf(p.days)} hari</b></div><div class="tile t-xp"><small>XP</small><b>${p.xp}</b></div><div class="tile t-ok"><small>TRYOUT</small><b>${tos.length}</b></div></div>
    <h2 class="sec">Riwayat tryout</h2>`;
  h += tos.length ? `<div class="list">${tos.map((t) => `<a class="row" href="#hasil-${esc(t.id)}"><span class="grow"><b>${esc(t.title)} · ${t.score.total}</b><small>${new Date(t.at).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' })} · ${SUBS.map((st) => st + ' ' + t.score.per[st].score).join(' · ')}</small></span><span class="pill ${t.score.passAll ? 'p-KUAT' : 'p-LEMAH'}">${t.score.passAll ? 'Lolos' : 'Belum lolos'}</span></a>`).join('')}</div>` : '<p class="muted">Belum ada tryout.</p>';
  h += '<h2 class="sec">Peta kekuatan per materi</h2><p class="muted">Dihitung dari semua soal yang pernah kamu jawab. Minimal 3 soal per materi.</p>';
  for (const st of SUBS) {
    const tags = PATH.filter((u) => u.s === st).map((u) => u.tag);
    h += `<p class="glabel s-txt s-${st}">${st}</p><div class="list">${tags.map((tg) => { const s = p.tags[tg], str = strength(s); return `<div class="row"><span class="grow"><b>${esc(tagLabel(tg))}</b><small>${s ? (st === 'TKP' ? 'Rata-rata ' + fmt1(s.s / s.a) + ' dari 5' : Math.round(s.s / s.m * 100) + '% benar') + ' · ' + s.a + ' soal' : 'Belum dikerjakan'}</small>${s ? `<span class="bar"><span class="fill s-bg-${st}" style="width:${Math.round(s.s / s.m * 100)}%"></span></span>` : ''}</span>${pill(str)}</div>`; }).join('')}</div>`;
  }
  view().innerHTML = h + '</div>';
}

// ---------- Pengaturan ----------
function renderSettings() {
  const pr = Store.s.profil;
  view().innerHTML = `<div class="wrap narrow"><h1>Pengaturan</h1>
    <h2 class="sec">Ujian</h2><div class="panel form">
      <fieldset><legend>Jalur pelamar (menentukan passing grade)</legend>${Object.entries(CFG.cat).map(([k, c]) => `<label class="radio"><input type="radio" name="cat" value="${k}" data-act="set-cat" ${pr.cat === k ? 'checked' : ''}><span><b>${esc(c.label)}</b><small>${c.cum ? 'Kumulatif ' + c.cum + ', TIU minimal ' + c.TIU : 'TWK ' + c.TWK + ' · TIU ' + c.TIU + ' · TKP ' + c.TKP}</small></span></label>`).join('')}</fieldset>
      <label class="field"><span>Tanggal ujian</span><input type="date" id="exam" value="${esc(pr.exam)}" data-act="set-exam"></label>
      <p class="muted">Ambang batas sesuai KepmenPANRB 674/2026.</p></div>
    <h2 class="sec">Belajar</h2><div class="panel form">
      <label class="toggle"><span><b>Efek suara</b><small>Bunyi setelah menjawab dan saat sesi selesai</small></span><input type="checkbox" data-act="set-sound" ${pr.sound ? 'checked' : ''}></label>
      <label class="toggle"><span><b>Timer 60 detik di kuis harian</b><small>Latihan tempo; tryout tetap 100 menit</small></span><input type="checkbox" data-act="set-timer" ${pr.timer ? 'checked' : ''}></label>
      <label class="toggle"><span><b>Durasi tryout 130 menit</b><small>Untuk pelamar disabilitas sensorik netra</small></span><input type="checkbox" data-act="set-netra" ${pr.netra ? 'checked' : ''}></label></div>
    <h2 class="sec">Data</h2><div class="panel"><p>Bank soal versi ${esc(DATA.version)} · ${DATA.Q.length.toLocaleString('id-ID')} soal.</p><p class="muted" id="syncinfo">${Store.ready ? 'Progres tersimpan di akun Claude-mu dan ikut ke perangkat lain.' : 'Progres tersimpan di browser ini. Masuk ke akun Claude agar ikut tersimpan di akun.'}</p>
      <button class="btn danger" data-act="reset">Hapus semua progres</button></div></div>`;
}

// ---------- Peristiwa ----------
document.addEventListener('click', (ev) => {
  const el = ev.target.closest('[data-act]'); if (!el || el.disabled) return;
  const act = el.dataset.act, d = el.dataset;
  if (el.tagName === 'INPUT' || el.tagName === 'SELECT') return;
  switch (act) {
    case 'sub': UI.sub = d.sub; try { localStorage.setItem('siapskd.sub', d.sub); } catch (e) { /* abaikan */ } renderPath(); break;
    case 'lesson': startLesson(d.tag, +d.i); break;
    case 'locked': dialog('Pelajaran terkunci', 'Selesaikan pelajaran sebelumnya di unit ini dulu.', [{ label: 'Oke', kind: 'primary' }]); break;
    case 'daily': startDaily(); break;
    case 'review': { const ids = shuffle(dueReview()).slice(0, 20); if (ids.length) startQuiz('PRACTICE', 'Pengulangan', ids.map((id) => DATA.byId.get(id)), false); break; }
    case 'resume-quiz': resumeQuiz(); break;
    case 'latsub': UI.latSub = d.sub; renderLatihan(); break;
    case 'practice': { const pool = [...UI.latSel].flatMap((t) => DATA.byTag.get(t) || []); const items = pick(pool, new Set(Store.s.prog.seen.PRACTICE), Math.min(UI.latN, pool.length)); startQuiz('PRACTICE', 'Latihan: ' + [...UI.latSel].slice(0, 2).map(tagLabel).join(', ') + (UI.latSel.size > 2 ? ' +' + (UI.latSel.size - 2) : ''), items, true); break; }
    case 'choose': if (!P.checked) { P.choice = d.k; renderPlayer(); } break;
    case 'judge': if (!P.checked) { P.judge = d.v === 'true'; renderPlayer(); } break;
    case 'key': if (!P.checked) { const k = d.k; if (k === '⌫') P.typed = P.typed.slice(0, -1); else if (k === '-') P.typed = P.typed.startsWith('-') ? P.typed.slice(1) : '-' + P.typed; else if (k === ',') { if (!P.typed.includes(',')) P.typed += (P.typed === '' || P.typed === '-') ? '0,' : ','; } else if (P.typed.length < 12) P.typed += k; renderPlayer(); } break;
    case 'check': check(); break;
    case 'next': nextEx(); break;
    case 'pclose':
      if (P.resumeKey) { stopTimer(); go(P.back); }
      else dialog('Keluar dari pelajaran?', 'Jawaban di pelajaran ini tidak disimpan dan pelajaran belum dihitung selesai.', [{ label: 'Keluar', kind: 'danger', act: () => { stopTimer(); const b = P.back; P = null; go(b); } }, { label: 'Lanjut belajar', kind: 'primary' }]);
      break;
    case 'pdone': { const b = P.back; P = null; go(b); break; }
    case 'prestart': { const { tag, idx } = P; P = null; startLesson(tag, idx); break; }
    case 'tryout-open': go(Store.s.aktif.tryout ? 'tryout-jalan' : 'tryout'); break;
    case 'tryout-start': startTryout(); break;
    case 'to-pick': { const a = Store.s.aktif.tryout, id = a.ids[a.idx]; a.ans[id] = d.k; Store.touch('aktif'); renderTryoutRun(); break; }
    case 'to-flag': { const a = Store.s.aktif.tryout, id = a.ids[a.idx]; a.flag[id] = !a.flag[id]; Store.touch('aktif'); renderTryoutRun(); break; }
    case 'to-prev': { const a = Store.s.aktif.tryout; a.idx = Math.max(0, a.idx - 1); Store.touch('aktif'); renderTryoutRun(); window.scrollTo(0, 0); break; }
    case 'to-next': { const a = Store.s.aktif.tryout; a.idx = Math.min(a.ids.length - 1, a.idx + 1); Store.touch('aktif'); renderTryoutRun(); window.scrollTo(0, 0); break; }
    case 'to-grid': TO.grid = !TO.grid; renderTryoutRun(); break;
    case 'to-go': { const a = Store.s.aktif.tryout; a.idx = +d.i; TO.grid = false; Store.touch('aktif'); renderTryoutRun(); window.scrollTo(0, 0); break; }
    case 'to-finish': { const a = Store.s.aktif.tryout, empty = a.ids.filter((id) => !a.ans[id]).length, rg = Object.values(a.flag).filter(Boolean).length; dialog('Selesaikan tryout?', `${empty} soal belum dijawab dan ${rg} ditandai ragu-ragu. Setelah selesai, jawaban tidak bisa diubah.`, [{ label: 'Selesai', kind: 'primary', act: finishTryout }, { label: 'Kembali ke soal' }]); break; }
    case 'revfilter': UI.revFilter = d.f; route(); break;
    case 'fs': { let fs = 1; try { fs = +localStorage.getItem('siapskd.fs') || 1; } catch (e) { /* bawaan */ } fs = Math.min(1.6, Math.max(0.85, fs + (+d.d) * 0.1)); try { localStorage.setItem('siapskd.fs', fs); } catch (e) { /* abaikan */ } const md = $('.md'); if (md) md.style.fontSize = fs + 'em'; break; }
    case 'markread': { const r = Store.s.prog.read, i = r.indexOf(d.id); if (i >= 0) r.splice(i, 1); else r.push(d.id); Store.touch('prog'); renderMateriPage(d.id); break; }
    case 'pagepractice': { const pg = DATA.pages.find((x) => x.id === d.id); const pool = pg.tags.flatMap((t) => DATA.byTag.get(t) || []); startQuiz('PRACTICE', 'Latihan: ' + pg.title, pick(pool, new Set(Store.s.prog.seen.PRACTICE), Math.min(10, pool.length)), true); break; }
    case 'reset': dialog('Hapus semua progres?', 'XP, streak, hasil tryout, statistik, dan jadwal pengulangan akan dihapus. Pengaturan tetap. Ini tidak bisa dibatalkan.', [{ label: 'Hapus', kind: 'danger', act: resetAll }, { label: 'Batal', kind: 'primary' }]); break;
  }
});
document.addEventListener('change', (ev) => {
  const el = ev.target, act = el.dataset.act, pr = Store.s.profil;
  if (act === 'latsel') { if (el.checked) UI.latSel.add(el.dataset.tag); else UI.latSel.delete(el.dataset.tag); renderLatihan(); }
  else if (act === 'latn') { UI.latN = +el.value; renderLatihan(); }
  else if (act === 'set-cat') { pr.cat = el.value; Store.touch('profil'); }
  else if (act === 'set-exam') { pr.exam = el.value; Store.touch('profil'); }
  else if (act === 'set-sound') { pr.sound = el.checked; Store.touch('profil'); if (el.checked) Sfx.play('ok'); }
  else if (act === 'set-timer') { pr.timer = el.checked; Store.touch('profil'); }
  else if (act === 'set-netra') { pr.netra = el.checked; Store.touch('profil'); }
});
document.addEventListener('keydown', (ev) => {
  if (location.hash !== '#sesi' || !P || P.summary || ev.target.closest('input,select,textarea') || !$('#dlg').hidden) return;
  const e = curEx(); if (!e) return;
  if (ev.key === 'Enter') { ev.preventDefault(); if (P.checked) nextEx(); else check(); return; }
  if (P.checked) return;
  const k = ev.key.toUpperCase();
  if (e.kind === 'choice' && 'ABCDE'.includes(k) && k.length === 1) { P.choice = k; renderPlayer(); }
  else if (e.kind === 'pick' && (k === 'A' || k === 'B')) { P.choice = e.pair['AB'.indexOf(k)][0]; renderPlayer(); }
  else if (e.kind === 'tf' && (k === 'B' || k === 'S')) { P.judge = k === 'B'; renderPlayer(); }
  else if (e.kind === 'type' && /^[0-9,]$/.test(ev.key)) { if (ev.key !== ',' || !P.typed.includes(',')) P.typed += ev.key; renderPlayer(); }
  else if (e.kind === 'type' && ev.key === 'Backspace') { P.typed = P.typed.slice(0, -1); renderPlayer(); }
});
function resetAll() {
  const keep = Store.s.profil;
  Store.s = Store.blank(); Store.s.profil = keep;
  ['prog', 'aktif'].forEach((p) => Store.touch(p));
  if (Store.ready && Store.db) Store.db.collection(`data/users/${Store.uid}/lists/tryout`).get().then((l) => l.docs.forEach((d) => Store.db.doc(`data/users/${Store.uid}/lists/tryout/${d.data().id}`).delete())).catch(() => {});
  go('beranda');
}

// ---------- Mulai ----------
async function boot() {
  Store.load();
  const status = $('#loadmsg');
  try {
    const res = await fetch('bank.json');
    const reader = res.body && res.body.getReader ? res.body.getReader() : null;
    let text;
    if (reader) {
      const chunks = []; let got = 0;
      for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); got += value.length; status.textContent = `Memuat bank soal… ${(got / 1048576).toFixed(1).replace('.', ',')} MB`; }
      const all = new Uint8Array(got); let off = 0; chunks.forEach((c) => { all.set(c, off); off += c.length; });
      text = new TextDecoder().decode(all);
    } else text = await res.text();
    indexBank(JSON.parse(text));
    DATA.pages = (await (await fetch('materi.json')).json()).pages;
  } catch (e) {
    status.textContent = 'Bank soal gagal dimuat. Muat ulang halaman.'; return;
  }
  buildPath();
  window.addEventListener('hashchange', route);
  route();
  Store.onSync = (changed) => { if (changed && location.hash !== '#sesi' && location.hash !== '#tryout-jalan') route(); const si = $('#syncinfo'); if (si) si.textContent = 'Progres tersimpan di akun Claude-mu dan ikut ke perangkat lain.'; };
  Store.connect();
}
boot();
