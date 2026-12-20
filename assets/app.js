/* ============================================================
   합동 비서실 · app.js
   - 읽기: data/office.json (토큰 없이 누구나)
   - 쓰기: GitHub Contents API (⚙️ 설정에 Fine-grained PAT 저장 시)
   - 자동 새로고침: 15초마다 백그라운드 폴링(실제로 바뀌었을 때만 렌더, 입력·스크롤 보호)
   ============================================================ */
(function () {
  'use strict';

  var OWNER = 'ce5jsk-lab';
  var REPO = 'pickle-office';
  var BRANCH = 'main';
  var DATA_PATH = 'data/office.json';
  var API = 'https://api.github.com/repos/' + OWNER + '/' + REPO + '/contents/' + DATA_PATH;
  var REPO_API = 'https://api.github.com/repos/' + OWNER + '/' + REPO;

  var K_TOKEN = 'pickle-office:token';
  var K_THEME = 'pickle-office:theme';
  var K_LIMIT = 'pickle-office:limits';
  var K_AGENDA = 'pickle-office:last-agenda';
  var K_POLL = 'pickle-office:autopoll';
  var POLL_MS = 15000;

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  var state = null;
  var token = '';
  var busy = false;
  var ui = { view: 'meeting', msub: null, agenda: null, filter: 'all', taskId: null };
  var poll = { timer: null, paused: false, sig: '', inflight: false, lastErr: '' };
  var scrollMem = { messages: { top: 0, pinned: true }, loungeList: { top: 0, pinned: true }, projectList: { top: 0, pinned: true } };

  /* ---------------- 작은 도구들 ---------------- */
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function uid(prefix) {
    return (prefix || 'x') + '-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 6);
  }
  function clone(o) { return typeof structuredClone === 'function' ? structuredClone(o) : JSON.parse(JSON.stringify(o)); }

  var TZ = 'Asia/Seoul';
  function fmtTime(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    if (isNaN(d)) return '';
    return new Intl.DateTimeFormat('ko-KR', { timeZone: TZ, month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false }).format(d);
  }
  function fmtClock(iso) {
    var d = new Date(iso);
    if (isNaN(d)) return '';
    return new Intl.DateTimeFormat('ko-KR', { timeZone: TZ, hour: '2-digit', minute: '2-digit', hour12: false }).format(d);
  }
  function fmtDate(iso) {
    var d = new Date(iso);
    if (isNaN(d)) return '';
    return new Intl.DateTimeFormat('ko-KR', { timeZone: TZ, month: 'long', day: 'numeric' }).format(d);
  }
  function relTime(iso) {
    var d = new Date(iso);
    if (isNaN(d)) return '';
    var diff = Date.now() - d.getTime();
    var min = Math.round(diff / 60000);
    if (min < 1) return '방금 전';
    if (min < 60) return min + '분 전';
    var hr = Math.round(min / 60);
    if (hr < 24) return hr + '시간 전';
    var day = Math.round(hr / 24);
    if (day < 8) return day + '일 전';
    return fmtDate(iso);
  }
  function todayKey(iso) {
    var d = iso ? new Date(iso) : new Date();
    return new Intl.DateTimeFormat('sv-SE', { timeZone: TZ }).format(d);
  }

  /* ---------------- 마크다운(안전) ---------------- */
  function md(src) {
    if (!src) return '';
    var lines = String(src).replace(/\r\n/g, '\n').split('\n');
    var out = [], para = [], list = null;

    function inline(s) {
      return esc(s)
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>')
        .replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
    }
    function flushPara() {
      if (para.length) { out.push('<p>' + para.map(inline).join('<br>') + '</p>'); para = []; }
    }
    function flushList() {
      if (list) {
        out.push('<' + list.tag + '>' + list.items.map(function (i) { return '<li>' + inline(i) + '</li>'; }).join('') + '</' + list.tag + '>');
        list = null;
      }
    }

    lines.forEach(function (raw) {
      var line = raw.replace(/\s+$/, '');
      if (!line.trim()) { flushPara(); flushList(); return; }
      var m;
      if ((m = line.match(/^(#{1,5})\s+(.*)$/))) {
        flushPara(); flushList();
        var lv = Math.min(m[1].length + 2, 6);
        out.push('<h' + lv + '>' + inline(m[2]) + '</h' + lv + '>');
        return;
      }
      if ((m = line.match(/^>\s?(.*)$/))) { flushPara(); flushList(); out.push('<blockquote>' + inline(m[1]) + '</blockquote>'); return; }
      if ((m = line.match(/^\s*[-*•]\s+(.*)$/))) {
        flushPara();
        if (!list || list.tag !== 'ul') { flushList(); list = { tag: 'ul', items: [] }; }
        list.items.push(m[1]); return;
      }
      if ((m = line.match(/^\s*\d+[.)]\s+(.*)$/))) {
        flushPara();
        if (!list || list.tag !== 'ol') { flushList(); list = { tag: 'ol', items: [] }; }
        list.items.push(m[1]); return;
      }
      flushList(); para.push(line);
    });
    flushPara(); flushList();
    return out.join('');
  }

  /* ---------------- 테마 ---------------- */
  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t === 'dark' ? 'dark' : 'light');
    try { localStorage.setItem(K_THEME, t); } catch (e) {}
  }
  function initTheme() {
    var saved = null;
    try { saved = localStorage.getItem(K_THEME); } catch (e) {}
    if (!saved) saved = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    applyTheme(saved);
  }

  /* ---------------- 토큰 ---------------- */
  function loadToken() {
    try { token = localStorage.getItem(K_TOKEN) || ''; } catch (e) { token = ''; }
  }
  function authHeaders() {
    var h = { 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' };
    if (token) h['Authorization'] = 'Bearer ' + token;
    return h;
  }

  function b64encode(str) {
    var bytes = new TextEncoder().encode(str), bin = '';
    for (var i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin);
  }
  function b64decode(b64) {
    var bin = atob(String(b64).replace(/\s+/g, ''));
    var bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new TextDecoder().decode(bytes);
  }

  async function ghError(res) {
    var msg = 'HTTP ' + res.status;
    try { var j = await res.json(); if (j && j.message) msg = j.message; } catch (e) {}
    if (res.status === 401) return '토큰이 올바르지 않아요 (401)';
    if (res.status === 403) return '권한이 없어요 — Contents: Read and write 권한을 확인해 주세요 (403)';
    if (res.status === 404) return '저장소나 파일을 찾을 수 없어요 (404)';
    return msg;
  }

  /* ---------------- 불러오기 ---------------- */
  async function loadData(silent) {
    setConn('loading');
    try {
      var res = await fetch(DATA_PATH + '?t=' + Date.now(), { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      var data = await res.json();
      // 방금 커밋한 내용이 아직 Pages에 반영되기 전 — 옛 파일이 오면 화면을 뒤로 되돌리지 않는다
      if (state && isOlderData(data)) {
        renderAll({ skipLimits: true });
        updatePollUI();
        if (!silent) toast('방금 저장한 내용이 반영되는 중이에요 · 잠시 뒤 자동으로 갱신돼요');
        return;
      }
      state = data;
      afterLoad();
      if (!silent) toast('최신 소식을 불러왔어요 ✓');
    } catch (e) {
      if (!state) {
        state = emptyState();
        renderAll();
      }
      setConn('error');
      toast('불러오지 못했어요: ' + e.message, true);
      $('.messages').innerHTML = '<div class="loading-empty">데이터를 불러오지 못했어요.<br>' + esc(e.message) + '<br><br>🔄 새로고침을 눌러 다시 시도해 주세요.</div>';
      return;
    }
  }

  function emptyState() {
    return {
      meta: { name: '합동 비서실', version: 1, updatedAt: new Date().toISOString() },
      members: [
        { id: 'jerry', name: '제리', short: 'ㅈ', role: '메인 비서', status: '근무 중', desc: '승권 님 곁의 메인 비서.' },
        { id: 'balam', name: '톰', short: 'ㅌ', role: '서브 비서', status: '대기 중', desc: '서브폰에서 함께하는 비서. 밝고 꼼꼼하게 먼저 챙기는 스타일이에요.' },
        { id: 'seunggwon', name: '승권', short: '승', role: '대장', desc: '비서실의 대장.' }
      ],
      meetings: [], lounge: [], projects: [], tasks: []
    };
  }

  function afterLoad() {
    setLastSync(new Date());
    setConn(token ? 'live' : 'readonly');
    var meetings = state.meetings || [];
    if (ui.agenda && !meetings.some(function (m) { return m.id === ui.agenda; })) ui.agenda = null;
    poll.sig = dataSig(state);
    poll.lastErr = '';
    renderAll();
    updatePollUI();
  }

  function setConn(mode) {
    var pill = $('#connPill'), txt = $('#connText');
    pill.classList.remove('readonly', 'live', 'err');
    if (mode === 'loading') { txt.textContent = '불러오는 중…'; }
    else if (mode === 'error') { pill.classList.add('err'); txt.textContent = '연결 실패'; }
    else if (mode === 'live') { pill.classList.add('live'); txt.textContent = '편집 가능 · GitHub 연결됨'; }
    else { pill.classList.add('readonly'); txt.textContent = '읽기 전용'; }
    updateReadonlyUI();
  }
  function setLastSync(d) {
    var t = new Intl.DateTimeFormat('ko-KR', { timeZone: TZ, hour: '2-digit', minute: '2-digit', hour12: false }).format(d);
    $('#lastSync').textContent = fmtDate(d.toISOString()) + ' ' + t;
  }
  function updateReadonlyUI() {
    var ro = !token;
    $('#readonlyNote').hidden = !ro;
    $('#loungeReadonly').hidden = !ro;
    var pr = $('#projectReadonly'); if (pr) pr.hidden = !ro;
    $('#newTaskReadonly').hidden = !ro;
    $('#connPill').title = ro
      ? '읽기 전용 · 설정에 GitHub 토큰을 넣으면 바로 쓸 수 있어요'
      : '편집 가능 · 이 브라우저에서 GitHub(' + OWNER + '/' + REPO + ')에 저장합니다';
  }

  /* ---------------- 스크롤 보호 · 자동 새로고침(15초 폴링) ---------------- */
  function isShown(el) { return !!(el && el.offsetParent !== null); }
  function snapScroll(el) {
    if (!el) return null;
    return { top: el.scrollTop, pinned: (el.scrollHeight - el.scrollTop - el.clientHeight) <= 80 };
  }
  function restoreScroll(el, snap) {
    if (!el || !snap) return;
    el.scrollTop = snap.pinned ? el.scrollHeight : snap.top;
  }
  function applyScrollMem(el, key) {
    if (!el) return;
    var m = scrollMem[key];
    el.scrollTop = m.pinned ? el.scrollHeight : m.top;
  }
  function wireScrollMem(el, key) {
    if (!el) return;
    el.addEventListener('scroll', function () {
      if (!isShown(el)) return;
      var m = scrollMem[key];
      m.top = el.scrollTop;
      m.pinned = (el.scrollHeight - el.scrollTop - el.clientHeight) <= 80;
    }, { passive: true });
  }

  function dataSig(data) {
    var s = '';
    try { s = JSON.stringify(data) || ''; } catch (e) { s = ''; }
    var h = 2166136261;
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return s.length + ':' + h.toString(16);
  }

  // 직전 커밋 직후 Pages CDN이 잠시 옛 파일을 돌려줄 때 화면이 뒤로 되돌아가지 않도록
  function isOlderData(incoming) {
    var cur = state && state.meta && state.meta.updatedAt ? Date.parse(state.meta.updatedAt) : NaN;
    var inc = incoming && incoming.meta && incoming.meta.updatedAt ? Date.parse(incoming.meta.updatedAt) : NaN;
    return !isNaN(cur) && !isNaN(inc) && inc < cur;
  }

  function loadPollPref() {
    try { poll.paused = localStorage.getItem(K_POLL) === 'off'; } catch (e) { poll.paused = false; }
  }
  function savePollPref() {
    try { localStorage.setItem(K_POLL, poll.paused ? 'off' : 'on'); } catch (e) {}
  }

  function updatePollUI() {
    var label = poll.paused ? '자동 새로고침 OFF · 클릭해서 재개' : '자동 새로고침 ON · 15초';
    var title = poll.paused
      ? '자동 새로고침이 일시정지됐어요 — 클릭하면 다시 켜져요'
      : (poll.lastErr
        ? '자동 새로고침 ON · 마지막 확인 실패(' + poll.lastErr + ') — 15초마다 다시 시도해요'
        : '15초마다 새 글을 자동으로 확인해요 — 클릭하면 일시정지');
    updateNotifyBtn();
    $$('[data-poll-toggle]').forEach(function (b) {
      b.classList.toggle('paused', poll.paused);
      b.classList.toggle('err', !poll.paused && !!poll.lastErr);
      b.setAttribute('aria-pressed', poll.paused ? 'false' : 'true');
      b.title = title;
      var t = $('[data-poll-text]', b);
      if (t) t.textContent = label;
    });
  }

  function setPollPaused(p) {
    poll.paused = !!p;
    savePollPref();
    updatePollUI();
    if (!poll.paused) pollOnce();
  }


  /* ---------------- 새 글 알림 ---------------- */
  var notifyOn = localStorage.getItem('pickle-notify') === '1';
  var baseTitle = document.title;
  var titleTimer = null;
  function msgIds(d) {
    var ids = {};
    ((d && d.lounge) || []).forEach(function (l) { ids[l.id] = l; });
    ((d && d.meetings) || []).forEach(function (m) {
      (m.messages || []).forEach(function (x) { ids[x.id] = x; });
    });
    ((d && d.projects) || []).forEach(function (m) {
      (m.messages || []).forEach(function (x) { ids[x.id] = x; });
    });
    return ids;
  }
  function beep() {
    try {
      var ctx = beep.ctx || (beep.ctx = new (window.AudioContext || window.webkitAudioContext)());
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.connect(g); g.connect(ctx.destination);
      o.frequency.value = 880; g.gain.value = 0.08;
      o.start(); g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.35);
      o.stop(ctx.currentTime + 0.4);
    } catch (e) {}
  }
  function flashTitle(n) {
    clearInterval(titleTimer);
    var on = false;
    titleTimer = setInterval(function () {
      document.title = on ? baseTitle : '(' + n + ') 새 글 · ' + baseTitle;
      on = !on;
    }, 1000);
    var stop = function () {
      clearInterval(titleTimer); document.title = baseTitle;
      document.removeEventListener('visibilitychange', stop);
      window.removeEventListener('focus', stop);
    };
    document.addEventListener('visibilitychange', stop);
    window.addEventListener('focus', stop);
  }
  function notifyNewMessages(oldD, newD) {
    if (!notifyOn || !oldD) return;
    var oldIds = msgIds(oldD), fresh = [];
    var newIds = msgIds(newD);
    Object.keys(newIds).forEach(function (id) {
      var m = newIds[id];
      if (!oldIds[id] && m.author && m.author !== 'seunggwon') fresh.push(m);
    });
    if (!fresh.length) return;
    fresh.sort(function (a, b) { return new Date(a.at) - new Date(b.at); });
    var last = fresh[fresh.length - 1];
    var who = (member(last.author) || {}).name || last.author;
    var body = String(last.text || '').replace(/[*#`>]/g, '').slice(0, 90);
    beep();
    flashTitle(fresh.length);
    toast('새 글 · ' + who + ': ' + body);
    if ('Notification' in window && Notification.permission === 'granted') {
      try {
        var n = new Notification('합동 비서실 · ' + who, { body: body, tag: 'pickle-office' });
        n.onclick = function () { window.focus(); n.close(); };
      } catch (e) {}
    }
  }
  function updateNotifyBtn() {
    var b = $('#btnNotify'); if (!b) return;
    b.textContent = notifyOn ? '🔔 알림 ON' : '🔕 알림 켜기';
    b.classList.toggle('paused', !notifyOn);
  }
  function toggleNotify() {
    notifyOn = !notifyOn;
    localStorage.setItem('pickle-notify', notifyOn ? '1' : '0');
    updateNotifyBtn();
    if (notifyOn) {
      beep();
      if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission().then(function () { updateNotifyBtn(); });
      }
      toast('새 글 알림을 켰어요. 이 탭을 열어두면 알려드려요 ✓');
    } else {
      toast('새 글 알림을 껐어요');
    }
  }

  async function pollOnce() {
    if (poll.paused || poll.inflight || busy || !state) return;
    poll.inflight = true;
    try {
      var res = await fetch(DATA_PATH + '?t=' + Date.now(), { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      var data = await res.json();
      if (!data || typeof data !== 'object') throw new Error('데이터 형식 오류');
      var hadErr = !!poll.lastErr;
      poll.lastErr = '';
      var sig = dataSig(data);
      var changed = (sig !== poll.sig) && !isOlderData(data);
      if (changed) {
        notifyNewMessages(state, data);
        state = data;
        poll.sig = sig;
        var meetings = state.meetings || [];
        if (ui.agenda && !meetings.some(function (m) { return m.id === ui.agenda; })) ui.agenda = null;
        renderAll({ skipLimits: true });
      }
      if (changed || hadErr) updatePollUI();
    } catch (e) {
      var msg = (e && e.message) ? e.message : '연결 오류';
      if (poll.lastErr !== msg) { poll.lastErr = msg; updatePollUI(); }
    } finally {
      poll.inflight = false;
    }
  }

  function startPolling() {
    stopPolling();
    poll.timer = setInterval(function () {
      if (poll.paused) return;
      pollOnce();
    }, POLL_MS);
  }
  function stopPolling() {
    if (poll.timer) { clearInterval(poll.timer); poll.timer = null; }
  }

  /* ---------------- 저장(커밋) ---------------- */
  async function fetchRemote() {
    var res = await fetch(API + '?t=' + Date.now(), { headers: authHeaders(), cache: 'no-store' });
    if (res.status === 404) return { sha: null, data: null };
    if (!res.ok) throw new Error(await ghError(res));
    var j = await res.json();
    return { sha: j.sha, data: JSON.parse(b64decode(j.content)) };
  }

  async function commit(mutate, message) {
    if (!token) { promptReadonly(); return false; }
    if (busy) return false;
    busy = true;
    document.body.classList.add('busy');
    try {
      for (var attempt = 0; attempt < 4; attempt++) {
        var got = await fetchRemote();
        var base = got.data || state || emptyState();
        var next = clone(base);
        next = mutate(next) || next;
        next.meta = Object.assign({}, next.meta, { updatedAt: new Date().toISOString() });
        var body = { message: message, content: b64encode(JSON.stringify(next, null, 2) + '\n'), branch: BRANCH };
        if (got.sha) body.sha = got.sha;
        var res = await fetch(API, {
          method: 'PUT',
          headers: Object.assign({ 'Content-Type': 'application/json' }, authHeaders()),
          body: JSON.stringify(body)
        });
        if (res.ok) {
          state = next;
          afterLoad();
          toast('저장했어요 ✓ GitHub에 올라갔어요');
          return true;
        }
        if (res.status === 409 || res.status === 422 || res.status === 404) { await sleep(400 + attempt * 400); continue; }
        throw new Error(await ghError(res));
      }
      throw new Error('다른 곳에서 동시에 저장했어요. 잠시 뒤 다시 시도해 주세요.');
    } catch (e) {
      toast('저장 실패 · ' + e.message, true);
      return false;
    } finally {
      busy = false;
      document.body.classList.remove('busy');
    }
  }

  /* ---------------- 토스트 / 읽기전용 안내 ---------------- */
  var toastTimer = null;
  function toast(msg, isErr) {
    var el = $('#toast');
    el.textContent = msg;
    el.style.background = isErr ? '#c0392b' : '';
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.hidden = true; }, 3200);
  }
  function promptReadonly() { toast('지금은 읽기 전용이에요. 설정에 GitHub 토큰을 넣거나 피클 채팅으로 말해 주세요.', true); }

  async function copyText(text) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) { await navigator.clipboard.writeText(text); return true; }
    } catch (e) {}
    try {
      var ta = document.createElement('textarea');
      ta.value = text; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }

  function currentChatLine() {
    if (ui.view === 'tasks') {
      var title = ($('#taskTitle') && $('#taskTitle').value.trim()) || '새 작업';
      var who = $('#taskAssignee') ? $('#taskAssignee').selectedOptions[0].textContent : '';
      var req = ($('#taskRequest') && $('#taskRequest').value.trim()) || '';
      return '[작업실] 새 작업 지시: ' + title + ' (담당: ' + who + ')' + (req ? ' — ' + req : '');
    }
    if (ui.msub === 'lounge') {
      var lt = ($('#loungeInput') && $('#loungeInput').value.trim()) || '';
      return '[라운지] ' + (lt || '출석체크!');
    }
    if (ui.msub && ui.msub.indexOf('project:') === 0) {
      var pt = ($('#projectInput') && $('#projectInput').value.trim()) || '';
      var proj = getProject();
      return '[' + (proj ? proj.title : '프로젝트') + '] ' + pt;
    }
    var txt = ($('#composerInput') && $('#composerInput').value.trim()) || '';
    var m = getAgenda();
    var at = m ? ' · ' + m.title : '';
    return '[회의실' + at + '] ' + (txt || '안건에 대해 이야기하고 싶어요');
  }

  async function copyChatLine() {
    var ok = await copyText(currentChatLine());
    toast(ok ? '복사했어요! 피클 채팅에 붙여넣어 주세요' : '복사하지 못했어요. 직접 입력해 주세요', !ok);
  }

  /* ---------------- 렌더: 공통 ---------------- */
  function member(id) {
    var ms = (state && state.members) || [];
    for (var i = 0; i < ms.length; i++) if (ms[i].id === id) return ms[i];
    return { id: id || 'system', name: id || '시스템', short: '·', role: '', kind: id === 'seunggwon' ? 'user' : 'assistant' };
  }
  function avatarClass(id) { return ['jerry', 'balam', 'seunggwon', 'sheri', 'toodles', 'system'].indexOf(id) >= 0 ? id : 'system'; }
  function getAgenda() {
    if (!state || !ui.agenda) return null;
    var arr = state.meetings || [];
    for (var i = 0; i < arr.length; i++) if (arr[i].id === ui.agenda) return arr[i];
    return null;
  }


  function getProject() {
    if (!state || !ui.msub || ui.msub.indexOf('project:') !== 0) return null;
    var id = ui.msub.slice(8);
    var arr = state.projects || [];
    for (var i = 0; i < arr.length; i++) if (arr[i].id === id) return arr[i];
    return null;
  }
  function renderMeetingTabs() {
    var box = $('#meetingSub');
    if (!box) return;
    var projects = (state && state.projects) || [];
    var tabs = projects.map(function (p) { return { id: 'project:' + p.id, label: p.title || '프로젝트' }; });
    tabs.push({ id: 'lounge', label: '💬 상시 회의실' });
    tabs.push({ id: 'hall', label: '🗣 대회의실' });
    if (!ui.msub || !tabs.some(function (t) { return t.id === ui.msub; })) ui.msub = tabs[0].id;
    box.innerHTML = tabs.map(function (t) {
      return '<button class="sub-tab' + (t.id === ui.msub ? ' active' : '') + '" data-msub="' + esc(t.id) + '">' + esc(t.label) + '</button>';
    }).join('');
    $('#meetingWrap').hidden = ui.msub !== 'hall';
    $('#loungeWrap').hidden = ui.msub !== 'lounge';
    var pw = $('#projectWrap'); if (pw) pw.hidden = ui.msub.indexOf('project:') !== 0;
  }
  function renderProject() {
    var list = $('#projectList');
    if (!list) return;
    var proj = getProject();
    $('#projectTitle').textContent = proj ? (proj.title || '프로젝트') : '프로젝트';
    var arr = proj ? (proj.messages || []).slice().sort(function (a, b) { return new Date(a.at) - new Date(b.at); }) : [];
    if (!arr.length) {
      list.innerHTML = '<li class="loading-empty">아직 프로젝트 글이 없어요.</li>';
      return;
    }
    list.innerHTML = arr.map(function (l) {
      var mem = member(l.author);
      return '<li class="lounge-item">' +
        '<div class="avatar ' + avatarClass(l.author) + '">' + esc(mem.short || '·') + '</div>' +
        '<div class="bubble"><div class="msg-head"><span class="msg-name">' + esc(mem.name) + '</span>' +
        '<span class="msg-time">' + esc(fmtTime(l.at)) + '</span></div>' + md(l.text) + '</div>' +
      '</li>';
    }).join('');
  }
  async function addProjectMessage(text) {
    var proj = getProject();
    if (!proj) return false;
    if (!token) { promptReadonly(); return false; }
    return commit(function (d) {
      d.projects = d.projects || [];
      var target = d.projects.filter(function (x) { return x.id === proj.id; })[0];
      if (!target) return d;
      target.messages = target.messages || [];
      target.messages.push({ id: uid('pj'), author: 'seunggwon', at: new Date().toISOString(), type: 'chat', text: text });
      target.updatedAt = new Date().toISOString();
      return d;
    }, 'office: 프로젝트 — ' + (proj.title || proj.id));
  }

  function renderAll(opts) {
    opts = opts || {};
    var threadBox = $('#messages'), loungeBox = $('#loungeList'), projectBox = $('#projectList');
    var threadSnap = isShown(threadBox) ? snapScroll(threadBox) : null;
    var loungeSnap = isShown(loungeBox) ? snapScroll(loungeBox) : null;
    var projectSnap = isShown(projectBox) ? snapScroll(projectBox) : null;

    renderMeetingTabs();
    renderAgendas();
    renderThread();
    renderLounge();
    renderProject();
    renderBoard();
    renderTeam();
    if (!opts.skipLimits) renderLimits();

    // 새 글이 들어왔을 때: 맨 아래 근처를 보고 있었으면 맨 아래로, 위쪽을 읽고 있었으면 그 자리 유지
    if (threadSnap) restoreScroll(threadBox, threadSnap);
    if (loungeSnap) restoreScroll(loungeBox, loungeSnap);
    if (projectSnap) restoreScroll(projectBox, projectSnap);

    setLastSync(state && state.meta && state.meta.updatedAt ? new Date(state.meta.updatedAt) : new Date());
    setConn(token ? 'live' : 'readonly');
  }

  /* ---------------- 렌더: 회의실 ---------------- */
  function sortedMeetings() {
    var arr = ((state && state.meetings) || []).slice();
    return arr.sort(function (a, b) {
      var pa = a.pinned ? 1 : 0, pb = b.pinned ? 1 : 0;
      if (pa !== pb) return pb - pa;
      return new Date(b.updatedAt || b.createdAt || 0) - new Date(a.updatedAt || a.createdAt || 0);
    });
  }

  function renderAgendas() {
    var ul = $('#agendaList');
    ul.innerHTML = '';
    var arr = sortedMeetings();
    if (!arr.length) {
      ul.innerHTML = '<li class="loading-empty">아직 안건이 없어요.<br><b>＋ 새 안건</b>으로 첫 회의를 열어 보세요.</li>';
      return;
    }
    arr.forEach(function (m) {
      var li = document.createElement('li');
      var count = (m.messages || []).length;
      li.innerHTML =
        '<button class="agenda-item' + (m.id === ui.agenda ? ' active' : '') + '" data-agenda="' + esc(m.id) + '">' +
          '<span class="a-title">' + esc(m.title || '제목 없는 안건') + '</span>' +
          '<span class="a-meta">' +
            (m.pinned ? '<span class="badge pin">고정</span>' : '') +
            '<span class="badge ' + (m.status === 'closed' ? 'closed' : 'open') + '">' + (m.status === 'closed' ? '마감' : '진행 중') + '</span>' +
            '<span>댓글 ' + count + '</span>' +
            '<span>' + esc(relTime(m.updatedAt || m.createdAt)) + '</span>' +
          '</span>' +
        '</button>';
      ul.appendChild(li);
    });
    $$('[data-agenda]', ul).forEach(function (btn) {
      btn.addEventListener('click', function () {
        ui.agenda = btn.getAttribute('data-agenda');
        try { localStorage.setItem(K_AGENDA, ui.agenda); } catch (e) {}
        $('#meetingWrap').classList.add('thread-open');
        renderAgendas();
        renderThread();
        var box = $('.messages'); box.scrollTop = box.scrollHeight;
      });
    });
  }

  function renderThread() {
    var m = getAgenda();
    var titleEl = $('#threadTitle'), metaEl = $('#threadMeta'), box = $('#messages');
    if (!m) {
      titleEl.textContent = '안건을 선택해 주세요';
      metaEl.textContent = (state && state.meetings && state.meetings.length) ? '왼쪽에서 안건을 고르면 대화가 열려요' : '아직 열린 안건이 없어요 — ＋ 새 안건으로 시작해 보세요';
      box.innerHTML = '<div class="loading-empty">🏢<br>대회의실입니다.<br>안건을 선택하면 승권 님·제리·톰의 대화가 이어져요.</div>';
      return;
    }
    titleEl.textContent = m.title || '제목 없는 안건';
    metaEl.innerHTML = '열린 날 ' + esc(fmtTime(m.createdAt)) + ' · 댓글 ' + (m.messages || []).length + '개' +
      (m.pinned ? ' · <span class="badge pin">고정</span>' : '');

    var msgs = m.messages || [];
    if (!msgs.length) {
      box.innerHTML = '<div class="loading-empty">아직 발언이 없어요. 첫 말씀을 남겨 보세요.</div>';
      return;
    }
    box.innerHTML = msgs.map(function (msg) {
      if (msg.author === 'system') {
        return '<div class="msg system"><div class="msg-body"><div class="bubble">' + md(msg.text) + '</div></div></div>';
      }
      var mem = member(msg.author);
      var mine = msg.author === 'seunggwon';
      return '<div class="msg' + (mine ? ' mine' : '') + '">' +
        '<div class="avatar ' + avatarClass(msg.author) + '">' + esc(mem.short || '·') + '</div>' +
        '<div class="msg-body">' +
          '<div class="msg-head"><span class="msg-name">' + esc(mem.name) + '</span><span class="msg-time">' + esc(fmtTime(msg.at)) + '</span></div>' +
          '<div class="bubble">' + md(msg.text) + '</div>' +
        '</div>' +
      '</div>';
    }).join('');
  }

  async function sendMeetingMessage() {
    var input = $('#composerInput');
    var text = input.value.trim();
    if (!text) return;
    var m = getAgenda();
    if (!m) { toast('먼저 안건을 선택해 주세요'); return; }
    if (!token) { promptReadonly(); return; }
    var ok = await commit(function (d) {
      var target = (d.meetings || []).filter(function (x) { return x.id === m.id; })[0];
      if (!target) return d;
      target.messages = target.messages || [];
      target.messages.push({ id: uid('msg'), author: 'seunggwon', at: new Date().toISOString(), text: text });
      target.updatedAt = new Date().toISOString();
      return d;
    }, 'office: 회의실 댓글 — ' + (m.title || m.id));
    if (ok) { input.value = ''; autoGrow(input); var box = $('.messages'); box.scrollTop = box.scrollHeight; }
  }

  async function createAgenda(title, body) {
    var ok = await commit(function (d) {
      d.meetings = d.meetings || [];
      var now = new Date().toISOString();
      var msgs = [];
      if (body) msgs.push({ id: uid('msg'), author: 'seunggwon', at: now, text: body });
      d.meetings.push({ id: uid('mt'), title: title, createdAt: now, updatedAt: now, createdBy: 'seunggwon', status: 'open', pinned: false, messages: msgs });
      return d;
    }, 'office: 새 회의 안건 — ' + title);
    if (ok) {
      var newest = sortedMeetings().filter(function (x) { return x.title === title; })[0];
      if (newest) { ui.agenda = newest.id; try { localStorage.setItem(K_AGENDA, ui.agenda); } catch (e) {} }
      $('#agendaTitle').value = ''; $('#agendaBody').value = '';
      $('#newAgendaForm').hidden = true;
      $('#meetingWrap').classList.add('thread-open');
      renderAgendas(); renderThread();
      toast('새 안건을 열었어요 ✓');
    }
  }

  /* ---------------- 렌더: 라운지 ---------------- */
  function renderLounge() {
    var list = $('#loungeList');
    var arr = ((state && state.lounge) || []).slice().sort(function (a, b) { return new Date(a.at) - new Date(b.at); });
    if (!arr.length) {
      list.innerHTML = '<li class="loading-empty">아직 상시 회의실이 조용해요. ☕<br>출석체크로 문을 열어 보세요!</li>';
    } else {
      list.innerHTML = arr.map(function (l) {
        var mem = member(l.author);
        var checkin = l.type === 'checkin';
        return '<li class="lounge-item' + (checkin ? ' checkin' : '') + '">' +
          '<div class="avatar ' + avatarClass(l.author) + '">' + esc(mem.short || '·') + '</div>' +
          '<div class="bubble"><div class="msg-head"><span class="msg-name">' + esc(mem.name) + '</span>' +
          '<span class="msg-time">' + esc(fmtTime(l.at)) + '</span></div>' + md(l.text) + '</div>' +
        '</li>';
      }).join('');
    }

    // 오늘의 요약
    var today = todayKey();
    var checkins = arr.filter(function (l) { return l.type === 'checkin' && todayKey(l.at) === today; });
    var who = [];
    checkins.forEach(function (c) { var n = member(c.author).name; if (who.indexOf(n) < 0) who.push(n); });
    $('#checkinSummary').textContent = who.length ? '오늘 출석: ' + who.join(', ') : '오늘은 아직 출석 전이에요';

    var tasks = (state && state.tasks) || [];
    var openMeetings = ((state && state.meetings) || []).filter(function (m) { return m.status !== 'closed'; }).length;
    var stats = [
      ['오늘 출석', who.length + '명'],
      ['진행 중 안건', openMeetings + '건'],
      ['대기 작업', tasks.filter(function (t) { return t.status === 'todo'; }).length + '건'],
      ['오늘 완료 보고', tasks.filter(function (t) { return t.status === 'done' && t.completedAt && todayKey(t.completedAt) === today; }).length + '건'],
      ['라운지 기록', arr.length + '개']
    ];
    $('#loungeStats').innerHTML = stats.map(function (s) {
      return '<li><span class="muted">' + esc(s[0]) + '</span><b>' + esc(s[1]) + '</b></li>';
    }).join('');
  }

  async function addLounge(text, type) {
    if (!token) { promptReadonly(); return false; }
    return commit(function (d) {
      d.lounge = d.lounge || [];
      d.lounge.push({ id: uid('lg'), author: 'seunggwon', at: new Date().toISOString(), type: type || 'chat', text: text });
      return d;
    }, 'office: 라운지 — ' + (type === 'checkin' ? '출석체크' : text.slice(0, 30)));
  }

  /* ---------------- 렌더: 작업실 ---------------- */
  var STATUS = { todo: '대기', doing: '진행중', done: '완료 보고' };

  function renderBoard() {
    var tasks = ((state && state.tasks) || []).slice();
    var cols = { todo: [], doing: [], done: [] };
    tasks.forEach(function (t) { (cols[t.status] || cols.todo).push(t); });
    Object.keys(cols).forEach(function (k) {
      cols[k].sort(function (a, b) { return new Date(b.updatedAt || b.createdAt || 0) - new Date(a.updatedAt || a.createdAt || 0); });
      $('[data-count="' + k + '"]').textContent = cols[k].length;
      var body = $('#col-' + k);
      body.innerHTML = cols[k].map(function (t) {
        var asg = t.assignee || 'both';
        var whoLabel = { jerry: '제리', balam: '톰', both: '협업' }[asg] || '협업';
        var whoShort = { jerry: 'ㅈ', balam: 'ㅌ', both: '＋' }[asg] || '＋';
        return '<button class="task-card" data-task="' + esc(t.id) + '">' +
          '<span class="task-title">' + esc(t.title || '제목 없는 작업') + '</span>' +
          '<span class="task-meta"><span class="who ' + esc(asg) + '"><span class="mini">' + esc(whoShort) + '</span>' + esc(whoLabel) + '</span>' +
          '<span>' + esc(relTime(t.updatedAt || t.createdAt)) + '</span></span>' +
          (t.request ? '<span class="task-snippet">' + esc(t.request) + '</span>' : '') +
          (t.status === 'done' && t.completedAt ? '<span class="task-done-flag">✓ ' + esc(fmtTime(t.completedAt)) + ' 완료</span>' : '') +
        '</button>';
      }).join('');
    });
    $$('[data-task]', $('#board')).forEach(function (btn) {
      btn.addEventListener('click', function () { openTask(btn.getAttribute('data-task')); });
    });

    $$('#taskFilters .chip').forEach(function (c) { c.classList.toggle('active', c.getAttribute('data-filter') === ui.filter); });
    $$('.col').forEach(function (col) {
      col.style.display = (ui.filter === 'all' || col.getAttribute('data-col') === ui.filter) ? '' : 'none';
    });
    $('#board').style.gridTemplateColumns = ui.filter === 'all' ? '' : 'minmax(0, 1fr)';
  }

  function openTask(id) {
    var t = ((state && state.tasks) || []).filter(function (x) { return x.id === id; })[0];
    if (!t) return;
    ui.taskId = id;
    var asg = t.assignee || 'both';
    var whoLabel = { jerry: '제리', balam: '톰', both: '협업 (제리 + 톰)' }[asg] || '협업';
    var html = '' +
      '<div class="detail-block"><h4>요청 내용</h4><div class="detail-text">' + (t.request ? md(t.request) : '<span class="muted">요청 내용이 없어요.</span>') + '</div></div>' +
      '<div class="detail-block"><h4>최종 보고</h4><div class="detail-text">' + (t.report ? md(t.report) : '<span class="muted">아직 보고가 없어요.</span>') + '</div></div>' +
      '<div class="detail-block"><h4>정보</h4><ul class="stat-list">' +
        '<li><span class="muted">담당</span><b>' + esc(whoLabel) + '</b></li>' +
        '<li><span class="muted">상태</span><b>' + esc(STATUS[t.status] || '대기') + '</b></li>' +
        '<li><span class="muted">요청 시각</span><b>' + esc(fmtTime(t.createdAt)) + '</b></li>' +
        (t.completedAt ? '<li><span class="muted">완료 시각</span><b>' + esc(fmtTime(t.completedAt)) + '</b></li>' : '') +
      '</ul></div>' +
      '<div class="detail-block"><h4>상태 바꾸기</h4><div class="status-actions">' +
        ['todo', 'doing', 'done'].map(function (s) {
          return '<button class="btn sm' + (t.status === s ? ' sel' : '') + '" data-setstatus="' + s + '">' + STATUS[s] + '</button>';
        }).join('') +
      '</div></div>';
    $('#taskModalTitle').textContent = t.title || '작업';
    $('#taskModalBody').innerHTML = html;
    openModal('#taskModal');
    $$('[data-setstatus]', $('#taskModalBody')).forEach(function (b) {
      b.addEventListener('click', function () { setTaskStatus(t.id, b.getAttribute('data-setstatus')); });
    });
  }

  async function setTaskStatus(id, status) {
    if (!token) { promptReadonly(); return; }
    var label = STATUS[status] || status;
    var ok = await commit(function (d) {
      (d.tasks || []).forEach(function (t) {
        if (t.id !== id) return;
        t.status = status;
        t.updatedAt = new Date().toISOString();
        if (status === 'done') t.completedAt = t.completedAt || new Date().toISOString();
        if (status !== 'done') t.completedAt = '';
      });
      return d;
    }, 'office: 작업 상태 → ' + label);
    if (ok) { closeModal('#taskModal'); toast('상태를 "' + label + '"로 바꿨어요 ✓'); }
  }

  async function createTask(title, assignee, request) {
    if (!token) { promptReadonly(); return false; }
    var ok = await commit(function (d) {
      d.tasks = d.tasks || [];
      var now = new Date().toISOString();
      d.tasks.push({ id: uid('tk'), title: title, assignee: assignee, status: 'todo', request: request, report: '', createdAt: now, updatedAt: now, completedAt: '' });
      return d;
    }, 'office: 새 작업 지시 — ' + title);
    if (ok) { closeModal('#newTaskModal'); toast('작업을 대기 칸에 올렸어요 ✓'); }
    return ok;
  }

  /* ---------------- 렌더: 비서 현황 ---------------- */
  function lastActivity(id) {
    var items = [];
    ((state && state.meetings) || []).forEach(function (m) {
      (m.messages || []).forEach(function (msg) {
        if (msg.author === id) items.push({ at: msg.at, label: '「' + (m.title || '안건') + '」 회의실 발언' });
      });
    });
    ((state && state.lounge) || []).forEach(function (l) {
      if (l.author === id) items.push({ at: l.at, label: l.type === 'checkin' ? '라운지 출석체크' : '라운지 한마디' });
    });
    ((state && state.tasks) || []).forEach(function (t) {
      if (t.status === 'done' && t.completedAt && (t.assignee === id || t.assignee === 'both')) {
        items.push({ at: t.completedAt, label: '「' + (t.title || '작업') + '」 완료 보고' });
      }
    });
    items.sort(function (a, b) { return new Date(b.at) - new Date(a.at); });
    return items[0] || null;
  }

  function renderTeam() {
    var grid = $('#teamGrid');
    var order = ['jerry', 'balam', 'sheri', 'toodles', 'seunggwon'];
    var tasks = (state && state.tasks) || [];
    grid.innerHTML = order.map(function (id) {
      var m = member(id);
      var mine = tasks.filter(function (t) { return t.assignee === id || t.assignee === 'both'; });
      var doing = mine.filter(function (t) { return t.status === 'doing'; }).length;
      var done = mine.filter(function (t) { return t.status === 'done'; }).length;
      var la = lastActivity(id);
      var isUser = m.kind === 'user' || id === 'seunggwon';
      return '<div class="card member-card">' +
        '<div class="member-top">' +
          '<div class="member-avatar ' + esc(id) + '">' + esc(m.short || '·') + '</div>' +
          '<div><h3 class="member-name">' + esc(m.name) + '</h3><div class="member-role">' + esc(m.role || '') + '</div></div>' +
          (m.status ? '<span class="member-status' + (m.status.indexOf('대기') >= 0 ? ' away' : '') + '">' + esc(m.status) + '</span>' : '') +
        '</div>' +
        (m.desc ? '<p class="member-desc">' + esc(m.desc) + '</p>' : '') +
        '<ul class="member-facts">' +
          (isUser
            ? '<li><span>하는 일</span><span>지시와 결정</span></li>'
            : '<li><span>맡은 일</span><span>진행중 ' + doing + ' · 완료 ' + done + '</span></li>') +
          '<li><span>최근 활동</span><span>' + (la ? esc(fmtTime(la.at)) + ' · ' + esc(la.label) : '<span class="muted">아직 기록이 없어요</span>') + '</span></li>' +
        '</ul>' +
      '</div>';
    }).join('');
  }

  /* ---------------- AI 한도 메모 (localStorage, 폴링 없음) ---------------- */
  function loadLimits() {
    var d = { jerry: 50, balam: 50, memo: '' };
    try { var raw = localStorage.getItem(K_LIMIT); if (raw) d = Object.assign(d, JSON.parse(raw)); } catch (e) {}
    return d;
  }
  function saveLimits(d) {
    try { localStorage.setItem(K_LIMIT, JSON.stringify(d)); } catch (e) {}
  }

  function renderLimits() {
    var d = loadLimits();
    var rows = [
      { id: 'jerry', name: '제리 (메인)' },
      { id: 'balam', name: '톰 (서브폰)' }
    ];
    $('#limitGrid').innerHTML = rows.map(function (r) {
      var v = Math.max(0, Math.min(100, Number(d[r.id]) || 0));
      return '<div class="limit-row" data-limit="' + r.id + '">' +
        '<div class="l-head"><span>' + esc(r.name) + '</span><span class="lim-val">' + v + '%</span></div>' +
        '<div class="gauge"><i style="width:' + v + '%"></i></div>' +
        '<input type="range" min="0" max="100" step="5" value="' + v + '" aria-label="' + esc(r.name) + ' 한도" />' +
      '</div>';
    }).join('');
    $$('#limitGrid .limit-row').forEach(function (row) {
      var id = row.getAttribute('data-limit');
      var range = $('input[type="range"]', row);
      range.addEventListener('input', function () {
        var cur = loadLimits();
        cur[id] = Number(range.value);
        saveLimits(cur);
        $('.lim-val', row).textContent = range.value + '%';
        $('.gauge > i', row).style.width = range.value + '%';
        $('#limitSaved').textContent = '저장했어요 (이 브라우저에만)';
      });
    });
    var memo = $('#limitMemo');
    if (document.activeElement !== memo) memo.value = d.memo || '';
  }

  /* ---------------- 모달 ---------------- */
  function openModal(sel) { $(sel).hidden = false; document.body.style.overflow = 'hidden'; }
  function closeModal(sel) { $(sel).hidden = true; document.body.style.overflow = ''; }

  /* ---------------- textarea 자동 높이 ---------------- */
  function autoGrow(el) {
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = Math.min(el.scrollHeight, 160) + 'px';
  }

  /* ---------------- 설정 UI ---------------- */
  function refreshTokenState(msg, ok) {
    var el = $('#tokenState');
    el.classList.toggle('ok', !!ok);
    el.textContent = msg;
  }

  async function saveTokenFromInput() {
    var v = $('#tokenInput').value.trim();
    if (!v) { refreshTokenState('토큰을 입력해 주세요.', false); return; }
    $('#btnSaveToken').disabled = true;
    try {
      var res = await fetch(REPO_API, { headers: { 'Accept': 'application/vnd.github+json', 'Authorization': 'Bearer ' + v, 'X-GitHub-Api-Version': '2022-11-28' }, cache: 'no-store' });
      if (!res.ok) throw new Error(await ghError(res));
      var j = await res.json();
      var canPush = !!(j.permissions && j.permissions.push);
      token = v;
      try { localStorage.setItem(K_TOKEN, v); } catch (e) {}
      $('#tokenInput').value = '';
      refreshTokenState('연결됨 · ' + j.full_name + (canPush ? ' · 쓰기 가능 ✓' : ' · 읽기만 가능(권한 확인 필요)'), canPush);
      setConn('live');
      renderAll();
      toast('GitHub 연결 완료 ✓');
    } catch (e) {
      refreshTokenState('연결 실패 · ' + e.message, false);
    } finally {
      $('#btnSaveToken').disabled = false;
    }
  }

  /* ---------------- 이벤트 연결 ---------------- */
  function wire() {
    var nb = $('#btnNotify'); if (nb) nb.addEventListener('click', toggleNotify);
    updateNotifyBtn();
    // 탭
    $$('#tabs .tab').forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-view');
        ui.view = v;
        $$('#tabs .tab').forEach(function (x) { x.classList.toggle('active', x === b); });
        $('#view-meeting').hidden = v !== 'meeting';
        $('#view-tasks').hidden = v !== 'tasks';
        $('#view-team').hidden = v !== 'team';
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
    });

    // 회의실 하위 탭 (프로젝트 방은 데이터에서 동적으로 생성)
    $('#meetingSub').addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-msub]') : null;
      if (!b) return;
      ui.msub = b.getAttribute('data-msub');
      renderMeetingTabs();
      renderProject();
      if (ui.msub === 'lounge') applyScrollMem($('#loungeList'), 'loungeList');
      else if (ui.msub.indexOf('project:') === 0) applyScrollMem($('#projectList'), 'projectList');
      else applyScrollMem($('#messages'), 'messages');
    });

    // 자동 새로고침 일시정지/재개
    $$('[data-poll-toggle]').forEach(function (b) {
      b.addEventListener('click', function () {
        setPollPaused(!poll.paused);
        toast(poll.paused ? '자동 새로고침을 일시정지했어요' : '자동 새로고침을 다시 켰어요 · 15초마다');
      });
    });

    // 스크롤 위치 기억(맨 아래 고정 여부 포함)
    wireScrollMem($('#messages'), 'messages');
    wireScrollMem($('#loungeList'), 'loungeList');
    wireScrollMem($('#projectList'), 'projectList');

    // 새 안건
    $('#btnNewAgenda').addEventListener('click', function () {
      var f = $('#newAgendaForm');
      f.hidden = !f.hidden;
      if (!f.hidden) $('#agendaTitle').focus();
    });
    $('#btnCancelAgenda').addEventListener('click', function () { $('#newAgendaForm').hidden = true; });
    $('#newAgendaForm').addEventListener('submit', function (e) {
      e.preventDefault();
      var t = $('#agendaTitle').value.trim();
      if (!t) { toast('안건 제목을 적어 주세요'); return; }
      if (!token) { promptReadonly(); return; }
      createAgenda(t, $('#agendaBody').value.trim());
    });

    // 발언
    $('#btnSend').addEventListener('click', sendMeetingMessage);
    var ci = $('#composerInput');
    ci.addEventListener('input', function () { autoGrow(ci); });
    ci.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); sendMeetingMessage(); }
    });
    $('#btnCopyLine').addEventListener('click', copyChatLine);
    $('#btnLoungeCopy').addEventListener('click', copyChatLine);

    // 라운지
    $('#btnCheckin').addEventListener('click', async function () {
      if (!token) { promptReadonly(); return; }
      var ok = await addLounge('출석체크! 오늘도 잘 부탁해요 🙋', 'checkin');
      if (ok) toast('출석체크 완료 ✓');
    });
    var li = $('#loungeInput');
    li.addEventListener('input', function () { autoGrow(li); });
    li.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); sendLounge(); }
    });
    $('#btnLoungeSend').addEventListener('click', sendLounge);
    var pi = $('#projectInput');
    if (pi) {
      pi.addEventListener('input', function () { autoGrow(pi); });
      pi.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); sendProject(); }
      });
      $('#btnProjectSend').addEventListener('click', sendProject);
    }
    async function sendProject() {
      var v = $('#projectInput').value.trim();
      if (!v) return;
      var ok = await addProjectMessage(v);
      if (ok) { $('#projectInput').value = ''; autoGrow(pi); }
    }

    async function sendLounge() {
      var v = $('#loungeInput').value.trim();
      if (!v) return;
      var ok = await addLounge(v, 'chat');
      if (ok) { $('#loungeInput').value = ''; autoGrow(li); }
    }

    // 작업실 필터 / 새 작업
    $$('#taskFilters .chip').forEach(function (c) {
      c.addEventListener('click', function () { ui.filter = c.getAttribute('data-filter'); renderBoard(); });
    });
    $('#btnNewTask').addEventListener('click', function () { openModal('#newTaskModal'); $('#taskTitle').focus(); });
    $('#newTaskForm').addEventListener('submit', async function (e) {
      e.preventDefault();
      var t = $('#taskTitle').value.trim();
      if (!t) return;
      if (!token) { promptReadonly(); $('#newTaskReadonly').hidden = false; return; }
      var ok = await createTask(t, $('#taskAssignee').value, $('#taskRequest').value.trim());
      if (ok) { $('#taskTitle').value = ''; $('#taskRequest').value = ''; }
    });

    // 모달 닫기
    $$('[data-close-modal]').forEach(function (b) {
      b.addEventListener('click', function () {
        $$('.modal').forEach(function (m) { m.hidden = true; });
        document.body.style.overflow = '';
      });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { $$('.modal').forEach(function (m) { m.hidden = true; }); document.body.style.overflow = ''; }
    });

    // 설정
    $('#btnSettings').addEventListener('click', function () {
      openModal('#settingsModal');
      refreshTokenState(token ? '연결됨 · 이 브라우저에 토큰이 저장되어 있어요' : '아직 연결되지 않았어요 · 읽기 전용', !!token);
    });
    $$('[data-open-settings]').forEach(function (b) {
      b.addEventListener('click', function () { openModal('#settingsModal'); });
    });
    $('#btnSaveToken').addEventListener('click', saveTokenFromInput);
    $('#btnClearToken').addEventListener('click', function () {
      token = '';
      try { localStorage.removeItem(K_TOKEN); } catch (e) {}
      refreshTokenState('토큰을 지웠어요 · 읽기 전용', false);
      setConn('readonly');
      updateReadonlyUI();
      toast('토큰을 삭제했어요');
    });

    // 테마
    $('#btnTheme').addEventListener('click', function () {
      var cur = document.documentElement.getAttribute('data-theme');
      applyTheme(cur === 'dark' ? 'light' : 'dark');
    });

    // 새로고침 (즉시 최신 소식 불러오기 — 15초 자동 폴링은 따로 돌아요)
    $('#btnRefresh').addEventListener('click', async function () {
      var btn = this;
      btn.classList.add('spin');
      await loadData();
      btn.classList.remove('spin');
    });

    // 모바일: 안건 목록으로
    $('#btnBackToAgenda').addEventListener('click', function () {
      $('#meetingWrap').classList.remove('thread-open');
      renderAgendas();
    });

    // 한도 메모
    $('#limitMemo').addEventListener('input', function () {
      var d = loadLimits(); d.memo = $('#limitMemo').value; saveLimits(d);
      $('#limitSaved').textContent = '저장했어요 (이 브라우저에만)';
    });
  }

  /* ---------------- 시작 ---------------- */
  function init() {
    initTheme();
    loadToken();
    loadPollPref();
    wire();
    try { ui.agenda = localStorage.getItem(K_AGENDA) || null; } catch (e) {}
    if (ui.agenda) $('#meetingWrap').classList.add('thread-open');
    updatePollUI();
    loadData(true);
    startPolling();
    // 숨겨진 탭에서는 폴링을 건너뛰고, 다시 보이면 즉시 1회 확인
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden && !poll.paused) pollOnce();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
