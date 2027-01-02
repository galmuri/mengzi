// 문의 게시판 API. Google 시트 > 확장 프로그램 > Apps Script 에 붙여 넣는다.
// 시트 열: A 작성일 | B 닉네임 | C 제목 | D 내용 | E 답변 | F 상태 | G 숨김
const SHEET = '게시판';
const MAX = {name: 20, title: 80, body: 2000};

// 시트에 '닫힘' 탭이 있으면 게시판을 닫는다 (재배포 불필요)
const closed_ = () => !!SpreadsheetApp.getActiveSpreadsheet().getSheetByName('닫힘');
const CLOSED = {ok: false, closed: true, error: '게시판을 잠시 닫았습니다.'};

// 처음 한 번 직접 실행: 시트를 만들고 권한을 승인한다.
function setup() {
  sheet_();
  MailApp.getRemainingDailyQuota();  // 메일 권한 승인용
}

function sheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET);
  if (!sh) {
    sh = ss.insertSheet(SHEET);
    sh.appendRow(['작성일', '닉네임', '제목', '내용', '답변', '상태(완료)', '숨김(아무 글자)']);
    sh.setFrozenRows(1);
  }
  return sh;
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  if (closed_()) return json_(CLOSED);
  const rows = sheet_().getDataRange().getValues().slice(1);
  const items = rows.map((r, i) => ({
    no: i + 1, date: new Date(r[0]).getTime(), name: String(r[1]), title: String(r[2]),
    body: String(r[3]), answer: String(r[4]),
    done: String(r[5]).trim() === '완료', hide: String(r[6]).trim() !== ''
  })).filter(x => !x.hide && x.title).reverse().slice(0, 200);
  return json_({ok: true, items});
}

// 길이 제한 + 수식 주입 방지 (=, +, -, @ 로 시작하면 문자열로 저장)
function clean_(v, max) {
  const s = String(v || '').trim().slice(0, max);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}

function doPost(e) {
  if (closed_()) return json_(CLOSED);
  let d;
  try { d = JSON.parse(e.postData.contents); } catch (err) { return json_({ok: false, error: '형식 오류'}); }
  if (d.website) return json_({ok: true});  // 봇 함정 칸

  const title = clean_(d.title, MAX.title), body = clean_(d.body, MAX.body);
  if (!title || !body) return json_({ok: false, error: '제목과 내용을 입력해 주세요.'});

  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    // 도배 방지: 전체 합계 10분에 10건
    const cache = CacheService.getScriptCache();
    const key = 'n' + Math.floor(Date.now() / 600000);
    const n = Number(cache.get(key) || 0);
    if (n >= 10) return json_({ok: false, error: '글이 몰리고 있습니다. 10분 뒤에 다시 시도해 주세요.'});
    cache.put(key, String(n + 1), 900);
    sheet_().appendRow([new Date(), clean_(d.name, MAX.name) || '익명', title, body, '', '', '']);
  } finally {
    lock.releaseLock();
  }

  try {
    MailApp.sendEmail(Session.getEffectiveUser().getEmail(), '[맹자 게시판] ' + title,
      body + '\n\n' + SpreadsheetApp.getActiveSpreadsheet().getUrl());
  } catch (err) {}
  return json_({ok: true});
}
