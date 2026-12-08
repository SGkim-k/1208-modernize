# 지킬 기능 체크리스트 (원본 2022-04-11 bakerydemo, Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)

기준: `notes/request.md`의 여덟 항목. 아래 "결과"는 2026-12-08에 8040 서버(원본)와 DB를 실제로 조회해 얻은 값이다.

확인 방법 표기: **[HTTP]** 실행 중인 8040 서버에 GET 요청 후 HTML/JSON 분석 · **[DB]** `bakerydemodb`를 읽기 전용(`mode=ro`)으로 조회 · **[코드]** 소스·템플릿을 읽음 · **[사용자 확인 필요]** 직접 조작해야 해서 아직 확인하지 못함.

## 0. 확인 중 발생한 DB 변경 (알려 둠)

- `/search/?q=bread` GET 한 번이 `wagtailsearch_query`에 검색어 `bread`(id 4)와 오늘 날짜의 조회 1건(`wagtailsearch_querydailyhits`, id 4)을 기록했다. 원인은 `bakerydemo/search/views.py:38-41`(`Query.get(...)` → `add_hit()`)이고, 앱의 원래 동작이다.
- 따라서 **올리기 전 기준값**은 `wagtailsearch_query` 4행 / `querydailyhits` 4행이다. 확인 전에는 3행 / 3행(chocolate · london · circus)이었다. `bakerydemodb`는 `.gitignore`에 있어 git 상태는 변하지 않는다.
- 이 외에는 DB를 쓰지 않았다. 문의 폼 POST는 `FormSubmission` 행을 만들기 때문에 보내지 않았다.

## 1. 실측한 수치 [DB]

| 항목 | 값 |
|---|---|
| `wagtailcore_page` 전체 | **31** (루트 1 + 사이트 페이지 30, 전부 live) |
| 이미지 (`wagtailimages_image`) | **37** |
| 렌디션 (`wagtailimages_rendition`) | 55 |
| 문서 (`wagtaildocs_document`) | 0 |
| 페이지 종류 | 홈 1 · 일반 1 · 갤러리 1 · 폼 1 · 블로그 인덱스 1 · 블로그 글 6 · 빵 인덱스 1 · 빵 11 · 매장 인덱스 1 · 매장 6 (+ 루트) |
| 사이트 | 호스트 `127.0.0.1`, 포트 **8000**, 루트 페이지 60 |
| 로케일 | `en` 하나 |
| 문의 접수 기록 (`wagtailforms_formsubmission`) | 1건 (2019-02-15, 페이지 69) |
| 검색 색인 (`wagtailsearch_indexentry`) | 72행 |
| StreamField `body` 열 | 일곱 테이블 모두 `TEXT` (JSON이 아님) |
| 마이그레이션 최신 | wagtailcore `0066`, wagtailimages `0023`, wagtailsearch `0006`, taggit `0004` |

## 2. 기능별 체크리스트

### 메뉴
- [x] `/` 접속 → 제목 `Welcome to the Wagtail Bakery!`, 브라우저 탭 제목 `Wagtail demo bakery` [HTTP] (`<title>`은 공백이 많은 형태로 나옴)
- [x] 위 메뉴 → 항목은 Breads · Locations · Blog · Gallery · Contact Us · About 여섯 개이고 각각 `/breads/` `/locations/` `/blog/` `/gallery/` `/contact-us/` `/about/` 로 이동 [HTTP, DB: `show_in_menus=1`이 이 여섯 페이지뿐]
- [x] 위 여섯 주소 모두 HTTP 200 [HTTP]
- [x] 마크업에 `navbar-toggle` 단추가 있고 `data-toggle="collapse"` `data-target="#main-navigation"`로 `<nav class="collapse navbar-collapse" id="main-navigation">`을 연다. 이 접기는 `jquery-1.12.4.min.js` + `bootstrap.min.js`(3.3.7)가 처리한다 [HTTP, 코드: `templates/includes/header.html:8,23`, `templates/base.html:42-43`]
- [ ] **[사용자 확인 필요]** 창 폭을 좁혀 ☰ 단추 클릭 → 메뉴가 열리고, 다시 클릭하면 접힌다. 서버가 보낸 HTML만 확인했고 실제 클릭 동작은 확인하지 못했다.
- [ ] **[사용자 확인 필요]** `top_menu.html`에는 `show_dropdown`인 항목에 `data-toggle="dropdown"` 하위 메뉴가 있다 [코드: `templates/tags/top_menu.html:7`]. 이번 데이터에서 하위 메뉴가 열리는 항목이 있는지는 확인하지 못했다.

### 블로그
- [x] `/blog/` → 글 6개가 `date_published` 내림차순 [HTTP, 코드: `blog/models.py:171-173`]
  1. The Great Icelandic Baking Show (2019-03-21) `/blog/icelandic-baking/`
  2. Desserts with Benefits (2019-02-24) `/blog/desserts-benefits/`
  3. Bread and Circuses (2019-02-14) `/blog/bread-circuses/`
  4. The Joy of (Baking) Soda (2019-02-08) `/blog/joy-baking-soda/`
  5. The Greatest Thing Since Sliced Bread (2019-02-02) `/blog/sliced-bread/`
  6. Tracking Wild Yeast (2019-01-12) `/blog/wild-yeast/`
- [x] 목록의 태그 단추는 여덟 개: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast (`/blog/tags/<slug>`) [HTTP]
- [x] `/blog/tags/yeast/` → 글 3개만 남는다: Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda [HTTP]
- [x] 태그별 글 수: yeast 3 · fermentation 2 · grain 2 · baking 1 · dessert 1 · fire 1 · sandwich 1 · soda 1 [DB]
- [x] `/blog/tags/nope/` (없는 태그) → HTTP 302로 `/blog/` 이동, 안내 메시지 설정 [HTTP, 코드: `blog/models.py:181-192`]. 메시지 문구가 화면에 보이는지는 확인하지 못했다.

### 빵
- [x] `/breads/` → 빵 11개 링크, 쪽 나눔 없음 [HTTP]. 목록: Anadama · Anpan · Appam · Arepa · Bagel · Baguette · Bammy · Bazin · Bhakri · Black bread · Bolani
- [x] `/breads/anadama-bread/` → 원산지 `United States (New England)`, 종류 `Yeast bread` [HTTP]
- [x] `/breads/appam-hoppers/` → 원산지 `India (Kerala)`, `Sri Lanka`(둘 다 표시), 종류 `Varies widely` [HTTP]
- [x] 그 밖의 빵 [DB]: Anpan = Japan / Sweet bun · Arepa = South America (Northern) / Cornbread

### 매장
- [x] `/locations/` → 매장 6곳: Hof · Reykjavik · Vik · Selfoss · Höfn · Akranes [DB, API]. 목록 링크 6개는 `/locations/akranes/` `hofn` `london` `new-york` `reykjavik` `wellington` [HTTP]
- [x] **주의: 주소(slug)와 제목이 어긋난 데이터가 원본 그대로 들어 있다.** `/locations/london/` = Vik, `/locations/new-york/` = Hof, `/locations/wellington/` = Selfoss. 올린 뒤에도 slug가 그대로여야 한다 [HTTP]
- [x] `/locations/london/` (Vik) → `Opening hours`가 요일별로 보인다: MON 6 a.m.–8 p.m. · TUES 5 a.m.–9 p.m. · WED 8 a.m.–6 p.m. · THUR 7 a.m.–7 p.m. · FRI Closed · SAT 7 a.m.–7 p.m. · SUN 9 a.m.–noon. 주소 `Klettsvegi 1, 870 Vík, Iceland` [HTTP]
- [x] `/locations/reykjavik/` → MON 9 a.m.–6 p.m. · TUES 9 a.m.–8 p.m. · WED 6 a.m.–6 p.m. · THUR 9 a.m.–10 p.m. · FRI 9 a.m.–6 p.m. · SAT 9 a.m.–1 p.m. · SUN Closed. 주소 `Laugavegur 36, 101 Reykjavík, Iceland` [HTTP]
- [x] 영업 상태 문구: 두 매장 모두 확인 시각에 `Sorry, this location is currently closed` (열려 있으면 `This location is currently open`) [HTTP, 코드: `templates/locations/location_page.html:22-25`]
- [x] 영업 상태는 서버 시각(`datetime.now()`, 시간대 없음)과 요일별 영업시간을 비교해 정해진다 [코드: `locations/models.py:184-197`]. 시각에 따라 달라지므로 4부 테스트는 시각을 고정해야 한다.
- [ ] **[사용자 확인 필요]** 영업 중인 시각에 `currently open` 문구가 나오는지. 확인한 시각에는 닫혀 있었다.

### 검색
- [x] `/search/?q=bread` → 결과 6개 [HTTP]: Bagel(`/breads/bagel/`) · Black bread(`/breads/black-bread/`) · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread. 글 · 빵이 섞여 나오고, 이 검색어에는 매장이 없다.
- [x] `/search/` (q 없음) → HTTP 200, 결과 없이 `You didn't search for anything!` [HTTP]
- [x] 검색은 글 · 빵 · 매장만 대상으로 하드코딩되어 있다. 쪽당 10개 [코드: `search/views.py:26-36,48`]
- [x] 검색은 GET 한 번에 DB에 검색어와 조회 수를 기록한다 (0번 참고) [코드: `search/views.py:38-41`]
- [ ] **[사용자 확인 필요]** 매장이 나오는 검색어(예: `london`, `reykjavik`)와 쪽 넘김(결과 10개 초과). 기록을 늘리지 않으려고 더 조회하지 않았다.

### 문의
- [x] `/contact-us/` → 폼이 보인다 (POST, CSRF). 항목: Subject · Your Name · Your Email · Purpose(드롭다운) · Body, 전부 필수 [HTTP, DB]
- [x] 접수 성공 시 감사 화면에 `Thanks! We've received your message and will get back to you shortly.`가 나온다 [DB: `thank_you_text`, 코드: `templates/base/form_page_landing.html`]
- [x] 개발 설정의 메일은 콘솔로 출력된다 (`settings/dev.py:5`). 받는 주소 `us@example.com`, 보내는 주소 `you@example.com`, 제목 `Contact message from Wagtail Demo site` [DB, 코드]
- [ ] **[사용자 확인 필요]** 폼을 실제로 보내면 감사 화면이 뜨는지, 필수 항목을 비웠을 때 오류가 나는지. 보내면 `FormSubmission`이 DB에 한 행 생기므로 직접 보낼 때 이 점을 감안한다 (현재 1건).

### 외부 연동 API (`/api/v2/`)
- [x] `/api/v2/pages/` → HTTP 200, 최상위 키 `meta`, `items`. `meta.total_count` = **30**, 한 쪽에 20개. 항목 키는 `id`, `meta`, `title` 셋뿐 [HTTP]
- [x] 항목 `meta` 키: `type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale` [HTTP]
- [x] `/api/v2/pages/60/` (홈) → 키 `id`, `meta`, `title`. `meta` 키는 `type`, `detail_url`, `html_url`, `slug`, `show_in_menus`, `seo_title`, `search_description`, `first_published_at`, `alias_of`, `parent`, `locale` [HTTP]
- [x] `detail_url`·`html_url`이 `http://127.0.0.1:8000/...`로 나온다. 서버를 8040으로 켜도 DB의 사이트 설정(포트 8000)을 따른다 [HTTP, DB]
- [x] `/api/v2/pages/?type=blog.BlogPage` → 6개 (id 62, 68, 72, 73, 74, 77) [HTTP]
- [x] `/api/v2/images/` → `total_count` 37, 한 쪽 20개. `/api/v2/documents/` → `total_count` 0 [HTTP]
- [x] 항목에는 사용자 정의 필드가 없다. `api_fields`를 정의한 모델이 코드에 없다 [코드: `bakerydemo/api.py`, 모델 파일에서 `api_fields` 검색 결과 없음]
- [x] 응답 원문을 `notes/baseline/`에 저장했다: `api-pages-list.json` · `api-pages-blogpage.json` · `api-pages-60-detail.json` · `api-images-list.json` · `api-documents-list.json`. 올린 뒤 같은 주소의 응답과 견주는 기준이다.
- [x] 요청 문서의 범위는 `/api/v2/pages/`이다. images · documents 엔드포인트는 `bakerydemo/api.py`에 등록돼 있어 참고로 기록했다.

### 데이터 (DB)
- [x] 페이지 31(루트 포함) · 이미지 37, 그리고 1번 표의 값이 기준이다 [DB]
- [x] 페이지 제목 · slug · 발행일이 API 저장본(`notes/baseline/`)과 위 목록에 있다.
- [ ] **[사용자 확인 필요]** "페이지와 이미지가 그대로"를 개수만으로 볼지, 제목 · 본문까지 볼지 정해야 한다. 본문(StreamField)은 지금 `TEXT` 열에 저장돼 있고, 올리는 과정에서 형식이 바뀐다(`gap.md` C-1 참고). 개수만 비교하면 이 변환의 손상을 놓칠 수 있다.

## 3. 사용자 확인 필요 요약

1. 좁은 창에서 ☰ 단추로 메뉴가 열리고 닫히는지 (메뉴)
2. `top_menu` 하위 드롭다운이 열리는 항목이 있는지 (메뉴)
3. 영업 중인 시각에 `currently open` 문구가 나오는지 (매장)
4. 매장이 나오는 검색어와 쪽 넘김 (검색)
5. 문의 폼 전송 → 감사 화면, 필수 항목 누락 시 오류 (문의) — 전송하면 DB에 접수 기록이 한 행 생긴다
6. "데이터가 그대로"의 기준을 개수로 할지 내용까지 할지 (데이터)

## 4. `docs/features.md`와 대조한 뒤의 보충 · 정정 (2026-12-08)

위 1~3번은 처음 쓴 그대로 두고, 대조해서 알게 된 점을 여기에만 덧붙인다. 근거와 확인 방법은 `docs/features.md`에 있다. `복사본` = DB를 복사한 `bakerydemodb.copy`에 Django 테스트 클라이언트로 요청한 결과(8040 서버의 DB는 바뀌지 않음).

**정정 (위 내용과 다른 것)**
- 빵 목록(`/breads/`)의 순서: 위 "빵" 절의 알파벳순 목록은 링크를 정렬해 적은 것이다. 실제 화면은 `first_published_at` 내림차순이라 **Bolani → Black bread → Bhakri → Bazin → Bammy → Baguette → Bagel → Arepa → Appam → Anpan → Anadama** 순서다 (`breads/models.py:182-185`).
- 매장 목록(`/locations/`)의 순서: 제목순 **Akranes → Hof → Höfn → Reykjavik → Selfoss → Vik** (`locations/models.py:114-118`). 위 "매장" 절의 링크 나열은 slug 정렬이다.
- 검색어 예시: 위 "사용자 확인 필요"의 `london`은 매장이 나오지 않는다 (**0개**, `No results found`). 매장이 나오는 예는 `reykjavik`(1개)다. `london`은 Vik 매장의 slug에만 있다.

**복사본에서 새로 확인된 것 (위에서 "사용자 확인 필요"였던 것)**
- 영업 상태: 시각을 고정하면 `currently open`이 나온다 (월 10:00에 6곳 모두 open, 금 10:00에 Vik만 closed). 브라우저의 8040 서버에서 영업 중 문구를 본 것은 아니다.
- 문의: 빈 폼은 `This field is required`와 함께 폼이 다시 나오고, 정상 제출은 감사 화면 + 접수 1건 + 메일 1통(`us@example.com`)이다. 브라우저의 CSRF 포함 전송은 여전히 사용자 확인 필요다.
- 없는 태그 `/blog/tags/nope/`: `/blog/`로 이동한 화면에 `There are no blog posts tagged with "nope"`가 나온다.
- 검색 쪽 넘김: `?page=2`는 HTTP 200이다. 결과가 10개를 넘는 검색어는 찾지 못해 실제 두 번째 쪽은 못 봤다.

**위에 없던 기능 (요청 여덟 항목 밖, `docs/features.md`에 근거와 함께 기록)**
- 머리의 검색창(`/search` → 301 → `/search/?q=…`), 사이트맵(`/sitemap.xml`, 30개), 갤러리(`/gallery/`, 사진 11장), 일반 페이지(`/about/`), 푸터 문구(스니펫), 빵부스러기, 블로그 글 상세의 저자 · 태그 링크, 빵 상세의 재료 목록(재료 5개), 매장 상세의 지도, 개발 전용 `/favicon.ico` · `/test404/` · `/test500/`, 관리 화면 로그인 이동(`/admin/` · `/django-admin/`), `/documents/`(문서 0건이라 404), 리다이렉트 미들웨어(등록 0건).
