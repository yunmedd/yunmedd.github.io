// node tools/test_closures.js — 공지 제목 → 휴진일 추출 점검
const fs = require('fs'), path = require('path'), assert = require('assert');
const src = fs.readFileSync(path.join(__dirname, '../assets/script.js'), 'utf8');
const body = src.match(/  function addClosures\(j\) \{[\s\S]*?\r?\n  \}\r?\n/)[0], ymdSrc = src.match(/  function ymd\(d\).*/)[0];
const run = (title, date) => new Function('title', 'date', 'var HOLIDAYS={},HOURS=[[],[1],[1],[1],[1],[1],[1]];function paintStatus(){}' + ymdSrc + '\n' + body + 'addClosures({notices:[{title:title,date:date}]});return Object.keys(HOLIDAYS).sort().join(" ")')(title, date || '2026-12-23');
const J = '2027-01-01 2027-01-02';   // 3일은 일요일(정기 휴진)이라 등록하지 않음
[
  ['2027년 1월 진료일정 안내, 1일~3일 휴진과 연휴 전 약 챙기기 두류동 윤형진내과', J],
  ['1월 1~3일 휴진', J], ['1월 1일(금)부터 3일(일)까지 휴진', J], ['1월 1, 2일, 3일 휴진', J],
  ['12월 31일~1월 2일 휴진', '2026-12-31 2027-01-01 2027-01-02'],
  ['12월 진료일정안내, 25일 성탄절 휴진과 연휴 전 챙길 것', '2026-11-23', '2026-12-25'],
  ['[휴진] 1월 15일 임시 휴진 안내', '2027-01-15'], ['1월 5일 휴진, 9일 휴진', '2027-01-05 2027-01-09'],
  ['11월 진료안내 대구 윤형진내과', ''], ['1월 진료안내 휴진 없음', ''], ['1월 2일 휴진 취소', ''],
  ['1월 20일 오후 휴진', ''], ['1월 2일부터 3일간 휴진', ''], ['1월 2일부터 휴진', ''], ['15일 휴진', ''],
  ['1월 2일 정상진료, 4일 휴진', '2027-01-04'], ['2월 30일 휴진', ''],
].forEach(c => { const want = c.pop(); assert.strictEqual(run(...c), want, c[0]); });
console.log('OK');
