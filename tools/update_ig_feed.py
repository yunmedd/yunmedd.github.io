#!/usr/bin/env python3
"""인스타그램 최신 릴스 5편 캐시 + index.html <!--IG:START/END--> 갱신 (베이스 엔진 v1.16, 바탕: firstyoupharm/home)
  IG_TOKEN=... [IG_USER_ID=...] python tools/update_ig_feed.py
- 통합 로그인(Instagram API with Facebook login) 시스템 사용자 토큰 — 만료 없음. 새 Meta 앱은 이 방식만 가능(2026-12 확인)
- 결과: assets/ig-feed.json, assets/ig/<id>.webp(540×960, 릴스 표지 9:16), index.html 마커 구간(build.py ig_cards와 같은 마크업)
- 실패하면 지난 캐시·화면을 그대로 둔다. 토큰은 출력하지 않는다.
"""
import html as H, io, json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

IG_HANDLE = 'yunmedd'
SITE_NAME = '윤형진내과'
COUNT, W, H_ = 5, 540, 960
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
OUT, IMG = ASSETS / 'ig-feed.json', ASSETS / 'ig'
API = 'https://graph.facebook.com'


def get(url, as_json=True):
    req = urllib.request.Request(url, headers={'User-Agent': 'clinic-site-feed'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r) if as_json else r.read()


def alt(caption):
    for line in (caption or '').splitlines():
        line = re.sub(r'#\S+', '', line).strip()
        if line:
            return line[:78]
    return f'{SITE_NAME} 건강 영상'.strip()


def thumb(data, path):
    from PIL import Image
    im = Image.open(io.BytesIO(data)).convert('RGB')
    w, h = im.size
    if w / h > W / H_:
        nw = int(h * W / H_); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w * H_ / W); t = max(0, (h - nh) // 2); im = im.crop((0, t, w, t + nh))
    im.resize((W, H_), Image.LANCZOS).save(path, 'WEBP', quality=78, method=6)


def ig_cards(posts):
    """build.py ig_cards와 같은 마크업(바꿀 때 두 곳 함께)"""
    return ''.join(f'<li><a href="{H.escape(p["url"])}" target="_blank" rel="noopener noreferrer" aria-label="{H.escape(p["alt"])} — 인스타그램에서 영상 보기"><img src="{p["img"]}" width="540" height="960" loading="lazy" decoding="async" alt="">'
                   '<span class="igplay" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8.5 5.8v12.4L18.4 12z"/></svg></span></a></li>' for p in posts[:5])


def render_index(posts):
    idx = ROOT / 'index.html'
    try: s = idx.read_text(encoding='utf-8')
    except OSError: return
    if '<!--IG:START-->' not in s or len(posts) < 3: return
    t = re.sub(r'<!--IG:START-->.*?<!--IG:END-->', lambda m: '<!--IG:START-->' + ig_cards(posts) + '<!--IG:END-->', s, count=1, flags=re.S)
    if t != s:
        tmp = idx.with_suffix('.tmp'); tmp.write_text(t, encoding='utf-8'); tmp.replace(idx); print('index.html 인스타 갤러리 갱신')


def main():
    token = os.environ.get('IG_TOKEN', '').strip()
    if not token:
        print('IG_TOKEN 없음 — 건너뜀'); return
    ig_id = os.environ.get('IG_USER_ID', '').strip()
    if not ig_id:
        q = urllib.parse.urlencode({'fields': 'id,username', 'access_token': token})
        accts = get(f'{API}/me/assigned_instagram_accounts?{q}').get('data', [])
        if not accts: raise SystemExit('토큰에 연결된 인스타 계정이 없습니다.')
        ig_id = next((a for a in accts if a.get('username') == IG_HANDLE), accts[0])['id']
    q = urllib.parse.urlencode({'fields': 'id,caption,media_product_type,thumbnail_url,permalink,timestamp', 'limit': 50, 'access_token': token})
    data = get(f'{API}/{ig_id}/media?{q}').get('data', [])
    data = [m for m in data if m.get('media_product_type') == 'REELS' and m.get('thumbnail_url')
            and m.get('permalink', '').startswith('https://www.instagram.com/')][:COUNT]
    if len(data) < 3: raise SystemExit(f'릴스 {len(data)}개 — 3개 미만이라 지난 캐시 유지')
    IMG.mkdir(parents=True, exist_ok=True)
    posts = []
    for m in data:
        f = IMG / f'{m["id"]}.webp'
        if not f.exists(): thumb(get(m['thumbnail_url'], False), f)
        posts.append({'id': m['id'], 'url': m['permalink'],
                      'alt': alt(m.get('caption')), 'img': f'assets/ig/{m["id"]}.webp', 'date': (m.get('timestamp') or '')[:10]})
    keep = {Path(p['img']).name for p in posts}
    for f in IMG.glob('*.webp'):
        if f.name not in keep: f.unlink()
    payload = {'updatedAt': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'handle': IG_HANDLE, 'posts': posts}
    tmp = OUT.with_suffix('.tmp'); tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding='utf-8'); tmp.replace(OUT)
    render_index(posts)
    print(f'인스타 릴스 {len(posts)}편 반영')


if __name__ == '__main__':
    sys.exit(main())
