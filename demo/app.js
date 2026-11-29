/* Token Lab 시연 화면. 데이터는 data.js (window.DEMO_DATA, build_data.py 가 만듦) 만 읽는다. */
(() => {
  "use strict";
  const D = window.DEMO_DATA;
  const $ = (s, el = document) => el.querySelector(s);
  const app = $("#app");

  const TURN_TYPE = {
    new: "새 질문", followup: "이어지는 질문", update: "설정 변경", recall: "이전 내용 회상",
    synthesis: "종합", same_doc_new_topic: "같은 문서 · 새 주제",
  };
  const ICON = {
    check: '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    x: '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    half: '<svg viewBox="0 0 24 24"><path d="M5 12h14"/></svg>',
    q: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v5M12 16v.5"/></svg>',
    gauge: '<svg viewBox="0 0 24 24"><path d="M4 18a8 8 0 1 1 16 0"/><path d="M12 18l4-6"/></svg>',
    file: '<svg viewBox="0 0 24 24"><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/></svg>',
    chev: '<svg class="chev" viewBox="0 0 24 24"><path d="M6 9l6 6 6-6"/></svg>',
    star: '<svg class="star" viewBox="0 0 24 24"><path d="M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6L3.3 9.3l6.1-.7z"/></svg>',
    book: '<svg viewBox="0 0 24 24"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/></svg>',
    db: '<svg viewBox="0 0 24 24"><ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/></svg>',
  };
  const MARK = '<svg class="avatar" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5v19M4.2 7l15.6 10M4.2 17L19.8 7" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>';

  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (n) => Math.round(n).toLocaleString("ko-KR");
  const pct = (v, d = 1) => (v == null ? "–" : `${Number(v).toFixed(d)}%`);
  const cutPct = (comp, base) => (base > 0 ? (1 - comp / base) * 100 : 0);
  const methodById = Object.fromEntries(D.methods.map((m) => [m.id, m]));
  const labelOf = (id) => methodById[id]?.label ?? id;

  /* ------------------------------------------------------------------ 상태 */
  const S = {
    dom: null, scen: null,
    sent: 0,          // 보낸 질문 수
    shown: [],        // 턴마다 보여 주는 기법 id
    tokOpen: [],      // 턴마다 토큰 패널 열림
    focus: null,      // {turn, method} 오른쪽 패널 기준
    busy: false,
  };
  const store = {
    get: (k, d) => { try { const v = localStorage.getItem("tokenlab." + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
    set: (k, v) => { try { localStorage.setItem("tokenlab." + k, JSON.stringify(v)); } catch {} },
  };

  /* ------------------------------------------------------------------ 계산 */
  const res = (t, m) => S.scen.turns[t]?.results?.[m];
  const hasResults = () => Object.keys(S.dom.stats || {}).length > 0;

  function verdictOf(t, m) {
    const r = res(t, m);
    if (!r) return { cls: "na", text: "결과 없음", icon: ICON.q, note: "" };
    const facts = S.scen.turns[t].facts;
    const main = facts.map((f, i) => ({ f, ok: r.facts[i] })).filter((x) => !x.f.setup);
    const k = main.filter((x) => x.ok).length, n = main.length;
    if (r.sf) return { cls: "bad", text: "요약 실패", icon: ICON.x, note: "압축 단계에서 요약을 만들지 못함" };
    if (r.nf) return { cls: "bad", text: "NOT FOUND", icon: ICON.x, note: "압축된 기록에서 근거를 찾지 못했다고 답함" };
    if (r.acc >= 0.999) return { cls: "ok", text: "정답", icon: ICON.check, note: `핵심 사실 ${k}/${n}` };
    if (r.acc > 0) return { cls: "part", text: "부분 정답", icon: ICON.half, note: `핵심 사실 ${k}/${n}` };
    return { cls: "bad", text: "오답", icon: ICON.x, note: `핵심 사실 ${k}/${n}` };
  }

  function cumulative(t, m) {
    let ci = 0, bi = 0, ct = 0, bt = 0;
    for (let i = 0; i <= t; i++) {
      const r = res(i, m), b = res(i, "none");
      if (!r || !b) continue;
      ci += r.in; bi += b.in;
      ct += r.in + r.out + r.cin + r.cout; bt += b.in + b.out + b.cin + b.cout;
    }
    return { ci, bi, ct, bt };
  }

  function scenarioSummary(scen) {
    let ci = 0, bi = 0, ok = 0, n = 0;
    for (const t of scen.turns) {
      const r = t.results?.[D.best], b = t.results?.none;
      if (!r || !b) continue;
      ci += r.in; bi += b.in; n++;
      if (r.acc >= 0.999 && !r.nf) ok++;
    }
    return n ? { cut: cutPct(ci, bi), ok, n } : null;
  }

  /* ------------------------------------------------------------------ 마크다운 (답변용 최소 구현) */
  function inline(s) {
    return s
      .replace(/`([^`]+)`/g, (_, c) => `<code>${c}</code>`)
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  }
  function md(src) {
    if ((src.match(/```/g) || []).length % 2) src += "\n```";
    const blocks = [];
    src = src.replace(/```[^\n]*\n?([\s\S]*?)```/g, (_, code) => {
      blocks.push(`<pre><code>${esc(code.replace(/\n$/, ""))}</code></pre>`);
      return `\u0000${blocks.length - 1}\u0000`;
    });
    const out = [];
    let list = null, para = [];
    const flushPara = () => { if (para.length) { out.push(`<p>${inline(para.join("<br>"))}</p>`); para = []; } };
    const flushList = () => { if (list) { out.push(`<${list.tag}>${list.items.map((x) => `<li>${inline(x)}</li>`).join("")}</${list.tag}>`); list = null; } };
    for (const raw of src.split("\n")) {
      const line = raw.trimEnd();
      const ph = line.match(/^\u0000(\d+)\u0000$/);
      const ul = line.match(/^\s*[-*]\s+(.*)$/);
      const ol = line.match(/^\s*\d+[.)]\s+(.*)$/);
      const h = line.match(/^(#{1,4})\s+(.*)$/);
      if (ph) { flushPara(); flushList(); out.push(blocks[+ph[1]]); continue; }
      if (!line.trim()) { flushPara(); flushList(); continue; }
      if (h) { flushPara(); flushList(); out.push(`<h4>${inline(esc(h[2]))}</h4>`); continue; }
      if (ul || ol) {
        flushPara();
        const tag = ul ? "ul" : "ol";
        if (!list || list.tag !== tag) { flushList(); list = { tag, items: [] }; }
        list.items.push(esc((ul || ol)[1]));
        continue;
      }
      if (list && /^\s{2,}/.test(raw)) { list.items[list.items.length - 1] += " " + esc(line.trim()); continue; }
      flushList(); para.push(esc(line));
    }
    flushPara(); flushList();
    return out.join("").replace(/\u0000(\d+)\u0000/g, (_, i) => blocks[+i]);
  }

  /* ------------------------------------------------------------------ 왼쪽 */
  function renderDomains() {
    $("#domainList").innerHTML = D.domains.map((d) => {
      const ready = Object.keys(d.stats || {}).length > 0;
      return `<button class="domain ${d === S.dom ? "active" : ""}" role="radio" aria-checked="${d === S.dom}" data-dom="${d.id}">
        <span class="d-icon">${d.id === "duckdb" ? ICON.db : ICON.book}</span>
        <span><div class="d-name">${esc(d.name)}</div><div class="d-desc">${esc(d.desc)}</div></span>
        <span class="d-status ${ready ? "ready" : ""}">${ready ? "결과 있음" : "실험 대기"}</span>
      </button>`;
    }).join("");
  }

  function renderScenarios() {
    const list = S.dom.scenarios;
    $("#scenarioCount").textContent = `${list.length}개`;
    $("#scenarioList").innerHTML = list.map((s) => {
      const sum = scenarioSummary(s);
      const meta = sum
        ? `<span class="good">−${sum.cut.toFixed(0)}%</span><span>최적 정답 ${sum.ok}/${sum.n}</span>`
        : "";
      return `<button class="scenario ${s === S.scen ? "active" : ""}" role="option" aria-selected="${s === S.scen}" data-scen="${s.id}" title="${esc(s.title)}">
        <div class="s-topic">${esc(s.topic || s.title)}</div>
        <div class="s-meta">${meta}<span>${s.turns.length}턴</span></div>
      </button>`;
    }).join("");
    const run = S.dom.run;
    $("#runMeta").innerHTML = run
      ? `run <b>${esc(run.run_id)}</b><br>답변 모델 ${esc(run.answer_model)} · 채점 ${esc([].concat(run.judge || []).join(", "))}<br>trial ${fmt(run.n_trials)}개 중 sample 0 표시`
      : `이 도메인은 아직 실험 결과가 없습니다.<br>build_data.py 의 DOMAINS 에 run 을 넣으면 채워집니다.`;
  }

  function selectDomain(id) {
    S.dom = D.domains.find((d) => d.id === id) || D.domains[0];
    store.set("domain", S.dom.id);
    const saved = store.get("scenario." + S.dom.id, null);
    renderDomains();
    selectScenario(saved && S.dom.scenarios.some((s) => s.id === saved) ? saved : S.dom.scenarios[0].id);
  }

  function selectScenario(id) {
    S.scen = S.dom.scenarios.find((s) => s.id === id) || S.dom.scenarios[0];
    store.set("scenario." + S.dom.id, S.scen.id);
    S.sent = 0; S.shown = []; S.tokOpen = []; S.focus = null; S.busy = false;
    streamToken++;
    renderScenarios();
    $("#chatTitle").textContent = S.scen.topic || S.scen.title;
    $("#chatSub").textContent = `${S.dom.name} · ${S.scen.title}`;
    renderChat();
    renderComposer();
    renderRight();
    const el = $(`.scenario[data-scen="${CSS.escape(S.scen.id)}"]`);
    el && el.scrollIntoView({ block: "nearest" });
  }

  /* ------------------------------------------------------------------ 채팅 */
  function renderEmpty() {
    const s = S.scen, st = S.dom.stats || {};
    const best = st[D.best];
    const sum = scenarioSummary(s);
    const cards = best
      ? `<div class="empty-cards">
          <div class="empty-card"><div class="k">질문 수</div><div class="v">${s.turns.length}<small> 턴</small></div></div>
          <div class="empty-card"><div class="k">이 시나리오 · 최적 기법 입력 절감</div><div class="v">−${sum.cut.toFixed(1)}<small>%</small></div></div>
          <div class="empty-card"><div class="k">전체 실험 · 정확도 유지율</div><div class="v">${best.retention_pct.toFixed(1)}<small>%</small></div></div>
        </div>`
      : `<div class="empty-cards"><div class="empty-card"><div class="k">질문 수</div><div class="v">${s.turns.length}<small> 턴</small></div></div>
          <div class="empty-card"><div class="k">첨부 문서</div><div class="v">${s.bundle.length}<small> 쪽</small></div></div>
          <div class="empty-card"><div class="k">실험 결과</div><div class="v"><small>대기 중</small></div></div></div>`;
    return `<div class="empty">
      <h1>대화가 길어져도<br><em>필요한 문맥만</em> 보냅니다</h1>
      <p>${esc(s.topic || "")} — 질문을 하나씩 보내면 기본으로 <b>원본(압축 없음)</b> 답변이 나오고, 답변 위 칩으로 다른 압축 기법의 답변과 토큰 사용량을 비교할 수 있습니다.</p>
      <div class="scen-en">${esc(s.title)} · 첨부 문서 ${s.bundle.length}쪽</div>
      ${cards}
    </div>`;
  }

  function renderChat() {
    const chat = $("#chat");
    if (!S.sent) { chat.innerHTML = renderEmpty(); return; }
    chat.innerHTML = "";
    for (let t = 0; t < S.sent; t++) { chat.append(userEl(t)); chat.append(aiEl(t)); }
  }

  function userEl(t) {
    const turn = S.scen.turns[t];
    const el = document.createElement("div");
    el.className = "msg-user"; el.dataset.turn = t;
    el.innerHTML = `<div class="bubble">${esc(turn.question)}</div>
      <div class="u-meta"><span>턴 ${t + 1}</span><span>·</span><span>${esc(TURN_TYPE[turn.turn_type] || turn.turn_type)}</span></div>`;
    return el;
  }

  function chipsHtml(t) {
    return D.methods.map((m, i) => {
      const v = verdictOf(t, m.id);
      const isBest = m.id === D.best;
      return `<button class="chip ${S.shown[t] === m.id ? "active" : ""} ${isBest ? "best" : ""}" data-turn="${t}" data-method="${esc(m.id)}" title="${esc(m.desc)} · ${v.text}">
        <span class="dot ${v.cls}"></span>${isBest ? ICON.star : ""}${esc(m.label)}<span class="key">${i + 1}</span></button>`;
    }).join("");
  }

  function tokPanelHtml(t, m) {
    const r = res(t, m), b = res(t, "none");
    if (!r || !b) return `<div class="muted">토큰 기록이 없습니다.</div>`;
    const c = cumulative(t, m);
    const row = (lbl, comp, base) => {
      const cp = cutPct(comp, base);
      return `<span class="lbl">${lbl}</span>
        <div class="meter" title="${fmt(comp)} / ${fmt(base)}"><i style="width:${Math.min(100, (comp / base) * 100)}%"></i></div>
        <span class="num">${fmt(comp)} <span class="muted">/ ${fmt(base)}</span> <span class="cut ${cp < 0 ? "neg" : ""}">${cp >= 0 ? "−" : "+"}${Math.abs(cp).toFixed(1)}%</span></span>`;
    };
    return `<div class="tok-grid">
      ${row("이번 턴 입력", r.in, b.in)}
      ${row(`턴 1–${t + 1} 누적 입력`, c.ci, c.bi)}
      ${row("누적 전체 (입력+출력+압축)", c.ct, c.bt)}
    </div>`;
  }

  function aiEl(t, { thinking = false } = {}) {
    const el = document.createElement("div");
    el.className = "msg-ai"; el.dataset.turn = t;
    el.innerHTML = `${MARK.replace('class="avatar"', `class="avatar ${thinking ? "thinking" : ""}"`)}
      <div class="ai-body">
        <div class="method-bar">${chipsHtml(t)}</div>
        <div class="verdict-row"></div>
        <div class="answer"></div>
        <div class="ai-foot">
          <button class="tok-toggle" data-turn="${t}" aria-pressed="${!!S.tokOpen[t]}">${ICON.gauge}토큰 사용량</button>
          <span class="composer-hint method-name"></span>
        </div>
        <div class="tok-panel ${S.tokOpen[t] ? "open" : ""}"></div>
      </div>`;
    if (!thinking) fillAi(el, t, false);
    return el;
  }

  function fillAi(el, t, animate) {
    const m = S.shown[t];
    const v = verdictOf(t, m);
    const r = res(t, m);
    $(".method-bar", el).innerHTML = chipsHtml(t);
    $(".verdict-row", el).innerHTML = `<span class="verdict ${v.cls}">${v.icon}${v.text}</span><span class="verdict-note">${esc(v.note)}</span>`;
    $(".method-name", el).textContent = labelOf(m);
    $(".tok-panel", el).innerHTML = tokPanelHtml(t, m);
    const ans = $(".answer", el);
    const html = r ? md(r.resp) : `<div class="placeholder"><div class="verdict-note" style="margin-bottom:6px">이 도메인은 아직 실험 결과가 없어 기준 답안을 대신 보여 줍니다.</div>${md(S.scen.turns[t].answer || "")}</div>`;
    if (!animate) { ans.innerHTML = html; return; }
    ans.classList.add("swap");
    setTimeout(() => { ans.innerHTML = html; ans.classList.remove("swap"); }, 160);
  }

  let streamToken = 0;
  function streamInto(el, text, done) {
    const my = ++streamToken;
    const ans = $(".answer", el);
    const dur = Math.min(2600, 500 + text.length * 4);
    const t0 = performance.now();
    const step = (now) => {
      if (my !== streamToken) return;
      const k = Math.min(text.length, Math.ceil(((now - t0) / dur) * text.length));
      ans.innerHTML = md(text.slice(0, k)) + (k < text.length ? '<span class="caret"></span>' : "");
      // 캐럿을 마지막 블록 안으로
      const caret = $(".caret", ans), last = ans.lastElementChild?.previousElementSibling;
      if (caret && last && /^(P|LI|UL|OL)$/.test(last.tagName)) (last.tagName.match(/UL|OL/) ? last.lastElementChild : last).append(caret);
      keepBottom();
      if (k < text.length) requestAnimationFrame(step); else done();
    };
    requestAnimationFrame(step);
  }

  let stick = true;
  const scroller = $("#chatScroll");
  scroller.addEventListener("scroll", () => { stick = scroller.scrollHeight - scroller.scrollTop - scroller.clientHeight < 80; });
  function keepBottom(force) { if (force || stick) scroller.scrollTop = scroller.scrollHeight; }

  function send() {
    if (S.busy || S.sent >= S.scen.turns.length) return;
    const t = S.sent;
    if (t === 0) $("#chat").innerHTML = "";
    S.busy = true; S.sent++; S.shown[t] = "none"; S.tokOpen[t] = false;
    const chat = $("#chat");
    chat.append(userEl(t));
    const el = aiEl(t, { thinking: true });
    chat.append(el);
    stick = true; keepBottom(true);
    renderComposer();
    S.focus = { turn: t, method: "none" };
    renderRight();
    setTimeout(() => {
      const r = res(t, "none");
      fillAi(el, t, false);
      const finish = () => { $(".avatar", el).classList.remove("thinking"); S.busy = false; renderComposer(); };
      if (r) streamInto(el, r.resp, finish); else finish();
    }, 650);
  }

  function switchMethod(t, m) {
    if (t == null || t >= S.sent || !methodById[m]) return;
    if (S.busy && t === S.sent - 1) { streamToken++; S.busy = false; $(`.msg-ai[data-turn="${t}"] .avatar`)?.classList.remove("thinking"); renderComposer(); }
    S.shown[t] = m;
    const el = $(`.msg-ai[data-turn="${t}"]`);
    if (el) fillAi(el, t, true);
    S.focus = { turn: t, method: m };
    renderRight();
  }

  function toggleTok(t) {
    if (t == null || t >= S.sent) return;
    S.tokOpen[t] = !S.tokOpen[t];
    const el = $(`.msg-ai[data-turn="${t}"]`);
    if (!el) return;
    $(".tok-toggle", el).setAttribute("aria-pressed", S.tokOpen[t]);
    $(".tok-panel", el).classList.toggle("open", S.tokOpen[t]);
    if (t === S.sent - 1) keepBottom();
  }

  function renderComposer() {
    const total = S.scen.turns.length, t = S.sent;
    const done = t >= total;
    $("#progress").textContent = `${Math.min(t, total)} / ${total}`;
    $("#composer").classList.toggle("done", done);
    const next = S.scen.turns[t];
    $("#nextTag").textContent = done ? "시나리오 끝" : `다음 · 턴 ${t + 1} · ${TURN_TYPE[next.turn_type] || next.turn_type}`;
    $("#nextQuestion").textContent = done ? "모든 질문을 보냈습니다. 답변 위 칩으로 기법별 결과를 비교하거나, 오른쪽 위 버튼으로 처음부터 다시 시작하세요." : next.question;
    $("#defaultMethodNote").textContent = "새 답변은 원본(압축 없음)으로 먼저 표시";
    $("#sendBtn").disabled = done || S.busy;
  }

  /* ------------------------------------------------------------------ 오른쪽 */
  function card(title, sub, body, open = true) {
    return `<details class="card" ${open ? "open" : ""}><summary>${title}${sub ? `<span class="sub">${sub}</span>` : ""}${ICON.chev}</summary><div class="card-body">${body}</div></details>`;
  }

  function renderRight() {
    const body = $("#rightBody");
    const openState = [...body.querySelectorAll("details")].map((d) => d.open);
    const f = S.focus;
    const m = f ? f.method : D.best;
    const meth = methodById[m];
    const st = (S.dom.stats || {})[m];
    const parts = [];

    // 보고 있는 기법
    let fs = "";
    if (f && res(f.turn, m) && res(f.turn, "none")) {
      const c = cumulative(f.turn, m);
      fs = `<div class="focus-stats">
        <div class="fs"><div class="k">턴 ${f.turn + 1}까지 누적 입력 절감</div><div class="v">${m === "none" ? "0" : "−" + cutPct(c.ci, c.bi).toFixed(1)}<small>%</small></div></div>
        <div class="fs"><div class="k">전체 실험 정확도 유지율</div><div class="v">${st ? st.retention_pct.toFixed(1) : "–"}<small>%</small></div></div>
      </div>`;
    } else if (st) {
      fs = `<div class="focus-stats">
        <div class="fs"><div class="k">전체 실험 입력 절감</div><div class="v">−${st.input_reduction_pct.toFixed(1)}<small>%</small></div></div>
        <div class="fs"><div class="k">정확도 유지율</div><div class="v">${st.retention_pct.toFixed(1)}<small>%</small></div></div>
      </div>`;
    }
    parts.push(`<div class="focus-card">
      <div class="f-k">${f ? `턴 ${f.turn + 1} 답변 · 보고 있는 기법` : "최적 기법"}</div>
      <div class="f-name">${esc(meth?.label ?? m)}${m === D.best ? '<span class="badge-best">BEST</span>' : ""}</div>
      <div class="f-desc">${esc(meth?.desc ?? "")}</div>${fs}</div>`);

    if (f) {
      parts.push(card("컨텍스트 사용량", `턴 ${f.turn + 1}`, contextUsage(f)));
      parts.push(card("턴별 입력 토큰", `원본 대비`, turnChart(f)));
      parts.push(card("답변 채점", verdictOf(f.turn, m).text, grading(f)));
    }
    parts.push(card("기법 비교 · 전체 실험", S.dom.run ? `${S.dom.scenarios.length}개 시나리오` : "결과 대기", compare(m), true));
    parts.push(card("근거 문서", `${S.scen.bundle.length}쪽`, pages(f), false));
    body.innerHTML = parts.join("");
    // 사용자가 접어 둔 카드는 다시 그려도 접힌 채로
    const dets = body.querySelectorAll("details");
    if (openState.length === dets.length) dets.forEach((d, i) => (d.open = openState[i]));
    bindChartHover(body);
  }

  // 차트는 viewBox 를 패널 폭에 맞춰 다시 그린다 (늘려서 글자가 커지지 않게)
  const chartW = () => Math.max(280, ($("#rightBody").clientWidth || 380) - 2 * 12 - 2 * 14 - 2);
  let rrq = 0;
  const rerenderRightSoon = () => { cancelAnimationFrame(rrq); rrq = requestAnimationFrame(renderRight); };
  window.addEventListener("resize", rerenderRightSoon);

  function contextUsage(f) {
    const r = res(f.turn, f.method), b = res(f.turn, "none");
    if (!r || !b) return `<div class="empty-right">이 턴의 토큰 기록이 없습니다.</div>`;
    const cp = cutPct(r.in, b.in);
    const c = cumulative(f.turn, f.method);
    return `<div class="ctx-big"><span class="n">${fmt(r.in)}</span><span class="of">/ 원본 ${fmt(b.in)} tok</span>
        <span class="cut">${f.method === "none" ? "기준선" : (cp >= 0 ? "−" : "+") + Math.abs(cp).toFixed(1) + "%"}</span></div>
      <div class="meter"><i style="width:${Math.min(100, (r.in / b.in) * 100)}%"></i></div>
      <div class="legend"><span><i class="l-comp"></i>${esc(labelOf(f.method))}</span><span><i class="l-none"></i>원본</span></div>
      <div class="tok-grid" style="margin-top:10px">
        <span class="lbl">대화 기록</span><span></span><span class="num">${fmt(r.hc)} <span class="muted">/ ${fmt(r.hraw)}</span></span>
        <span class="lbl">출력 (추론 포함)</span><span></span><span class="num">${fmt(r.out)} <span class="muted">/ ${fmt(b.out)}</span></span>
        <span class="lbl">압축에 쓴 LLM</span><span></span><span class="num">${fmt(r.cin + r.cout)}</span>
        <span class="lbl">누적 입력 1–${f.turn + 1}</span><span></span><span class="num">${fmt(c.ci)} <span class="muted">/ ${fmt(c.bi)}</span></span>
        <span class="lbl">누적 전체</span><span></span><span class="num">${fmt(c.ct)} <span class="muted">/ ${fmt(c.bt)}</span> <span class="cut">${f.method === "none" ? "" : "−" + cutPct(c.ct, c.bt).toFixed(1) + "%"}</span></span>
      </div>`;
  }

  function turnChart(f) {
    const n = S.sent, m = f.method;
    if (!n || !res(0, "none")) return `<div class="empty-right">결과가 없습니다.</div>`;
    const W = chartW(), H = 150, pl = 34, pr = 6, pt = 8, pb = 20;
    const max = Math.max(...Array.from({ length: n }, (_, i) => res(i, "none")?.in || 0), 1);
    const nice = Math.ceil(max / 5000) * 5000 || 5000;
    const slot = (W - pl - pr) / Math.max(n, 6);
    const bw = Math.max(4, Math.min(18, slot - 2));
    const y = (v) => pt + (H - pt - pb) * (1 - v / nice);
    let g = `<g class="grid">`;
    for (let k = 0; k <= 2; k++) { const v = (nice / 2) * k; g += `<line x1="${pl}" x2="${W - pr}" y1="${y(v)}" y2="${y(v)}"/>`; }
    g += `</g><g class="axis">`;
    for (let k = 0; k <= 2; k++) { const v = (nice / 2) * k; g += `<text x="${pl - 6}" y="${y(v) + 3}" text-anchor="end">${v >= 1000 ? v / 1000 + "k" : v}</text>`; }
    let bars = "";
    for (let i = 0; i < n; i++) {
      const b = res(i, "none")?.in || 0, c = res(i, m)?.in || 0;
      const x = pl + slot * i + (slot - bw) / 2;
      const on = i === f.turn;
      const rb = (h, top, w, xx, fill, stroke) => {
        const r = Math.min(4, w / 2, h);
        return `<path d="M${xx},${H - pb} V${top + r} q0,-${r} ${r},-${r} H${xx + w - r} q${r},0 ${r},${r} V${H - pb} Z" fill="${fill}" ${stroke ? `stroke="${stroke}" stroke-width="1"` : ""}/>`;
      };
      bars += rb(H - pb - y(b), y(b), bw, x, "#efe9de", on ? "#6c6a64" : "#b5ada0");
      if (m !== "none") bars += rb(H - pb - y(c), y(c), Math.max(2, bw - 6), x + 3, on ? "#a9583e" : "#cc785c");
      bars += `<rect class="hit" data-turn="${i}" data-tip="${esc(`<b>턴 ${i + 1}</b><br>원본 ${fmt(b)} tok${m !== "none" ? `<br>${labelOf(m)} ${fmt(c)} tok <span class='t-dim'>(−${cutPct(c, b).toFixed(1)}%)</span>` : ""}`)}" x="${pl + slot * i}" y="${pt}" width="${slot}" height="${H - pt}" fill="transparent"/>`;
      if (n <= 12 || i % 2 === 0 || on) g += `<text x="${x + bw / 2}" y="${H - 5}" text-anchor="middle" ${on ? 'style="fill:#141413;font-weight:500"' : ""}>${i + 1}</text>`;
    }
    g += `</g>`;
    return `<div class="chart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="턴별 입력 토큰 막대 그래프">${g}${bars}</svg></div>
      <div class="legend"><span><i class="l-none"></i>원본 입력</span>${m !== "none" ? `<span><i class="l-comp"></i>${esc(labelOf(m))}</span>` : ""}</div><div class="cmp-note">막대를 누르면 그 턴의 답변으로 이동합니다. 원본 막대(테두리) 안의 색 막대가 압축 후 입력입니다.</div>`;
  }

  function grading(f) {
    const turn = S.scen.turns[f.turn];
    const r = res(f.turn, f.method);
    const v = verdictOf(f.turn, f.method);
    const facts = turn.facts.map((fact, i) => {
      const ok = r ? !!r.facts[i] : null;
      const ev = turn.evidence.filter((e) => e.fact_idx === i);
      const quotes = ok === false ? ev.map((e) => `<div class="quote">“${esc(e.quote)}”<span class="src">${e.page ? esc(e.page) : `사용자 발화 · 턴 ${(e.user_turn ?? 0) + 1}`}</span></div>`).join("") : "";
      const tags = [
        fact.source === "user" ? '<span class="tag user">사용자 값</span>' : '<span class="tag">문서</span>',
        fact.setup ? '<span class="tag">설정 확인 · 점수 제외</span>' : "",
      ].join("");
      return `<li class="fact ${ok === false ? "bad" : "ok"}">${ok === false ? ICON.x : ok ? ICON.check : ICON.q}
        <div><div class="ft">${esc(fact.text)}</div><div class="tags">${tags}</div>${quotes}</div></li>`;
    }).join("");
    return `<div class="verdict-row"><span class="verdict ${v.cls}">${v.icon}${v.text}</span><span class="verdict-note">${esc(v.note)}</span></div>
      <ul class="facts">${facts}</ul>
      <div class="gold"><div class="k">기준 답안</div>${esc(turn.answer || "")}</div>
      <div class="cmp-note">빨간 인용은 놓친 사실의 근거입니다. 압축 과정에서 이 문장이 빠지거나 다른 조각에 밀리면 답변에서도 사라집니다.</div>`;
  }

  function compare(m) {
    const st = S.dom.stats || {};
    if (!Object.keys(st).length) return `<div class="empty-right">이 도메인은 실험 결과가 없습니다.</div>`;
    const G = D.goals;
    // 산점도: x = 입력 절감률, y = 정확도 유지율
    const W = chartW(), H = 220, pl = 34, pr = 10, pt = 10, pb = 28;
    const xMin = 0, xMax = 80, yMin = 50, yMax = 105;
    const X = (v) => pl + ((v - xMin) / (xMax - xMin)) * (W - pl - pr);
    const Y = (v) => pt + (1 - (Math.max(yMin, Math.min(yMax, v)) - yMin) / (yMax - yMin)) * (H - pt - pb);
    let s = `<rect x="${X(G.input_reduction_pct)}" y="${Y(yMax)}" width="${X(xMax) - X(G.input_reduction_pct)}" height="${Y(G.retention_pct) - Y(yMax)}" fill="#f3e1d8" rx="4"/>`;
    s += `<text class="lbl" x="${X(xMax) - 4}" y="${Y(G.retention_pct) - 5}" text-anchor="end" style="fill:#a9583e">목표 영역</text>`;
    s += `<g class="grid">${[50, 60, 70, 80, 90, 100].map((v) => `<line x1="${pl}" x2="${W - pr}" y1="${Y(v)}" y2="${Y(v)}"/>`).join("")}</g>`;
    s += `<g class="axis">${[50, 70, 90, 100].map((v) => `<text x="${pl - 5}" y="${Y(v) + 3}" text-anchor="end">${v}</text>`).join("")}
      ${[0, 20, 40, 60, 80].map((v) => `<text x="${X(v)}" y="${H - 14}" text-anchor="middle">${v}</text>`).join("")}
      <text x="${(pl + W - pr) / 2}" y="${H - 1}" text-anchor="middle">입력 토큰 절감률 (%) →</text>
      <text x="${pl + 4}" y="${pt + 8}" text-anchor="start">↑ 정확도 유지율 (%)</text></g>`;
    const shownIds = new Set(D.methods.map((x) => x.id));
    const dots = Object.entries(st).sort(([a], [b]) => (shownIds.has(a) ? 1 : 0) - (shownIds.has(b) ? 1 : 0) || (a === D.best) - (b === D.best));
    for (const [id, v] of dots) {
      if (v.input_reduction_pct == null || v.retention_pct == null) continue;
      const cx = X(v.input_reduction_pct), cy = Y(v.retention_pct);
      const shown = shownIds.has(id), best = id === D.best, sel = id === m;
      const r = best ? 7 : shown ? 5 : 3.5;
      const fill = best ? "#cc785c" : shown ? "#3d3d3a" : "#c9c2b6";
      const tip = `<b>${esc(labelOf(id))}</b>${shown ? "" : `<br><span class='t-dim'>${esc(id)}</span>`}<br>입력 절감 ${v.input_reduction_pct.toFixed(1)}% · 유지율 ${v.retention_pct.toFixed(1)}%`;
      s += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${fill}" stroke="#faf9f5" stroke-width="2"/>`;
      if (sel) s += `<circle cx="${cx}" cy="${cy}" r="${r + 4}" fill="none" stroke="#141413" stroke-width="1.5"/>`;
      if (best || sel) s += `<text class="lbl" x="${cx + (cx > W - 110 ? -(r + 6) : r + 6)}" y="${cy + (cy < pt + 40 ? r + 14 : -r - 3)}" text-anchor="${cx > W - 110 ? "end" : "start"}">${esc(labelOf(id))}</text>`;
      s += `<circle class="hit" cx="${cx}" cy="${cy}" r="${Math.max(10, r + 4)}" fill="transparent" data-tip="${esc(tip)}" ${shown ? `data-method="${esc(id)}"` : ""}/>`;
    }
    const rows = D.methods.map((x) => {
      const v = st[x.id];
      if (!v) return "";
      const passR = v.input_reduction_pct >= G.input_reduction_pct, passA = v.retention_pct >= G.retention_pct;
      const goal = x.id === "none" ? '<span class="muted-soft">기준</span>' : passR && passA ? '<span class="pass">달성</span>' : `<span class="fail">${!passR ? "절감 부족" : "정확도 하락"}</span>`;
      return `<tr class="${x.id === m ? "sel" : ""}" data-method="${esc(x.id)}">
        <td class="m-name">${x.id === D.best ? "★ " : ""}${esc(x.label)}</td>
        <td>${x.id === "none" ? "–" : pct(v.input_reduction_pct)}</td>
        <td>${pct(v.accuracy * 100)}</td>
        <td>${pct(v.retention_pct)}</td>
        <td>${goal}</td></tr>`;
    }).join("");
    return `<div class="chart"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="기법별 입력 토큰 절감률과 정확도 유지율 산점도">${s}</svg></div>
      <div class="legend"><span><i style="background:#cc785c;border-radius:50%"></i>최적</span><span><i style="background:#3d3d3a;border-radius:50%"></i>시연 기법</span><span><i style="background:#c9c2b6;border-radius:50%"></i>그 밖의 ${Object.keys(st).length - D.methods.length}종</span></div>
      <table class="cmp-table">
        <thead><tr><th>기법</th><th>입력 절감</th><th>정확도</th><th>유지율</th><th>목표</th></tr></thead>
        <tbody>${rows}</tbody></table>
      <div class="cmp-note">목표: 입력 토큰 절감률 ${G.input_reduction_pct}% 이상 · 정확도 유지율 ${G.retention_pct}% 이상. 유지율 = 압축 정확도 / 원본 정확도 (같은 턴끼리 짝지음). 행을 누르면 마지막 답변을 그 기법으로 바꿉니다.</div>`;
  }

  function pages(f) {
    const hit = new Set(f ? S.scen.turns[f.turn].pages : []);
    return `<ul class="pages">${S.scen.bundle.map((p) => `<li class="${hit.has(p) ? "hit" : ""}">${ICON.file}<span>${esc(p)}</span></li>`).join("")}</ul>
      <div class="cmp-note">${f ? "강조된 문서가 이번 질문의 정답 근거입니다. " : ""}위키: ${esc(S.dom.wiki)}</div>`;
  }

  /* ------------------------------------------------------------------ 툴팁 */
  const tip = $("#tooltip");
  function bindChartHover(root) {
    root.querySelectorAll("[data-tip]").forEach((el) => {
      el.addEventListener("pointerenter", () => { tip.innerHTML = el.dataset.tip; tip.classList.add("show"); });
      el.addEventListener("pointermove", (e) => {
        const w = tip.offsetWidth, h = tip.offsetHeight;
        let x = e.clientX + 14, y = e.clientY + 14;
        if (x + w > innerWidth - 8) x = e.clientX - w - 14;
        if (y + h > innerHeight - 8) y = e.clientY - h - 14;
        tip.style.left = x + "px"; tip.style.top = y + "px";
      });
      el.addEventListener("pointerleave", () => tip.classList.remove("show"));
    });
  }

  /* ------------------------------------------------------------------ 패널 폭 · 접기 */
  const LIM = { left: [220, 480], right: [320, 680] };
  function setW(side, w) {
    const [a, b] = LIM[side];
    w = Math.max(a, Math.min(b, Math.round(w)));
    document.documentElement.style.setProperty(`--${side}-w`, w + "px");
    store.set(`w.${side}`, w);
    if (S.scen) rerenderRightSoon();
  }
  document.querySelectorAll(".resizer").forEach((rz) => {
    const side = rz.dataset.side;
    rz.addEventListener("pointerdown", (e) => {
      e.preventDefault(); rz.setPointerCapture(e.pointerId);
      rz.classList.add("dragging"); document.body.classList.add("resizing");
      const move = (ev) => setW(side, side === "left" ? ev.clientX : innerWidth - ev.clientX);
      const up = () => { rz.classList.remove("dragging"); document.body.classList.remove("resizing"); rz.removeEventListener("pointermove", move); rz.removeEventListener("pointerup", up); };
      rz.addEventListener("pointermove", move); rz.addEventListener("pointerup", up);
    });
    rz.addEventListener("dblclick", () => setW(side, side === "left" ? 300 : 400));
    rz.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      const cur = parseInt(getComputedStyle(document.documentElement).getPropertyValue(`--${side}-w`));
      const d = (e.key === "ArrowRight" ? 16 : -16) * (side === "left" ? 1 : -1);
      setW(side, cur + d);
    });
  });
  function togglePane(side, force) {
    const cls = `${side}-collapsed`;
    const on = force ?? !app.classList.contains(cls);
    app.classList.add("animating");
    app.classList.toggle(cls, on);
    store.set(`collapsed.${side}`, on);
    setTimeout(() => { app.classList.remove("animating"); rerenderRightSoon(); }, 320);
  }

  /* ------------------------------------------------------------------ 이벤트 */
  $("#domainList").addEventListener("click", (e) => { const b = e.target.closest("[data-dom]"); if (b) selectDomain(b.dataset.dom); });
  $("#scenarioList").addEventListener("click", (e) => { const b = e.target.closest("[data-scen]"); if (b) selectScenario(b.dataset.scen); });
  $("#sendBtn").addEventListener("click", send);
  $("#resetBtn").addEventListener("click", () => selectScenario(S.scen.id));
  $("#toggleLeft").addEventListener("click", () => togglePane("left"));
  $("#toggleRight").addEventListener("click", () => togglePane("right"));
  $("#closeRight").addEventListener("click", () => togglePane("right", true));
  $("#chat").addEventListener("click", (e) => {
    const chip = e.target.closest(".chip");
    if (chip) return switchMethod(+chip.dataset.turn, chip.dataset.method);
    const tk = e.target.closest(".tok-toggle");
    if (tk) return toggleTok(+tk.dataset.turn);
    const ai = e.target.closest(".msg-ai");
    if (ai && !window.getSelection().toString()) { const t = +ai.dataset.turn; S.focus = { turn: t, method: S.shown[t] }; renderRight(); }
  });
  $("#rightBody").addEventListener("click", (e) => {
    const row = e.target.closest("[data-method]");
    if (row) {
      const t = S.focus ? S.focus.turn : S.sent - 1;
      if (t >= 0) return switchMethod(t, row.dataset.method);
      S.focus = null; return;
    }
    const bar = e.target.closest("rect.hit[data-turn]");
    if (bar) {
      const t = +bar.dataset.turn;
      S.focus = { turn: t, method: S.shown[t] };
      renderRight();
      $(`.msg-ai[data-turn="${t}"]`)?.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.target.closest("input, textarea, select, [contenteditable]")) return;
    const last = S.focus ? S.focus.turn : S.sent - 1;
    if (e.key === "Enter" && !e.target.closest("button, summary, .resizer")) { e.preventDefault(); send(); }
    else if (/^[1-9]$/.test(e.key) && D.methods[+e.key - 1] && last >= 0) switchMethod(last, D.methods[+e.key - 1].id);
    else if (e.key === "t" || e.key === "T") toggleTok(last);
    else if (e.key === "[") togglePane("left");
    else if (e.key === "]") togglePane("right");
    else if (e.key === "R" && e.shiftKey) selectScenario(S.scen.id);
  });

  /* ------------------------------------------------------------------ 시작: 글꼴이 준비된 뒤 보여 준다 */
  setW("left", store.get("w.left", 300));
  setW("right", store.get("w.right", 400));
  if (store.get("collapsed.left", false)) app.classList.add("left-collapsed");
  if (store.get("collapsed.right", false)) app.classList.add("right-collapsed");
  selectDomain(store.get("domain", D.domains[0].id));

  const fontLoads = ["400", "500"].map((w) => document.fonts.load(`${w} 16px "Maple Mono KR"`, "가A1"));
  const timeout = new Promise((r) => setTimeout(() => r("timeout"), 6000));
  Promise.race([Promise.all(fontLoads).then(() => document.fonts.ready), timeout]).then((r) => {
    if (r === "timeout" || !document.fonts.check('500 16px "Maple Mono KR"', "가")) console.warn("Maple Mono KR 을 불러오지 못했습니다. fonts/ 폴더를 확인하세요.");
    requestAnimationFrame(() => document.body.classList.add("fonts-ready"));
  });
})();
