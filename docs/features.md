# 현재 서버 기능 일람 (원본 bakerydemo, 8040)

작성일 2026-12-08. 출발점은 `notes/request.md`의 여덟 항목이고, 실제 URL 설정 · 뷰 · 모델 · 템플릿을 읽고 서버 응답과 대조했다.

## 확인한 환경

| 항목 | 값 | 확인 방법 |
|---|---|---|
| 8040을 연 프로세스 | PID 38100 — `…\.tools\python\cpython-3.10-windows-x86_64-none\python.exe manage.py runserver 8040`. 부모 39724는 `…\bakerydemo\.venv\Scripts\python.exe manage.py runserver 8040` | `Get-NetTCPConnection -LocalPort 8040 -State Listen`, `Get-CimInstance Win32_Process` |
| 이 프로젝트인가 | 예. 프로세스의 작업 폴더는 읽지 못했다. 대신 아래 셋이 모두 이 프로젝트와 맞는다. ① `.venv`의 `manage.py runserver 8040` 실행 명령, ② 응답이 이 저장소의 템플릿 · 데이터(`Welcome to the Wagtail Bakery!`, 블로그 글 6개, 빵 11개 등)와 일치, ③ API의 `total_count`(30)와 DB의 사이트 설정(`127.0.0.1:8000`)이 `bakerydemodb`와 일치 | HTTP 응답, 읽기 전용 DB 조회 |
| 응답 헤더 | `Server: WSGIServer/0.2 CPython/3.10.22` | `curl -D - http://127.0.0.1:8040/about/` |
| Python | 3.10.22 | 위 헤더, `.venv\pyvenv.cfg` |
| Django | 4.0.10 | `.venv\Lib\site-packages\Django-4.0.10.dist-info`. 서버가 실제로 이 판을 쓰는지는 응답 헤더 `Cross-Origin-Opener-Policy`(Django 4.0부터 기본)와 일치하는 정도로만 확인했다. 판 번호 자체를 서버에 물어보지는 못했다. |
| Wagtail | 2.16.3 | `.venv\Lib\site-packages\wagtail-2.16.3.dist-info` |
| 설정 | `bakerydemo.settings.dev` (`DEBUG=True`, 메일은 콘솔 출력) | `manage.py:11`, `settings/dev.py` |
| DB | SQLite `bakerydemo\bakerydemodb` | `settings/base.py:116-121` |
| 저장소 | 커밋 `e6ce35a`, 태그 `legacy-start` (원본 `64a1021`, 2022-04-11) | `git log`, `git tag` |

## 확인 상태 표기

- **[서버]** 실행 중인 8040 서버에 GET으로 직접 확인. 서버의 DB를 바꾸는 동작은 하지 않았다.
- **[복사본]** 8040 서버 대신, DB를 복사한 `bakerydemodb.copy`에 Django 테스트 클라이언트로 요청해서 확인했다. 메일은 테스트용 메모리 보관함으로 받았다. 데이터가 바뀌는 동작(검색 기록, 문의 접수)은 여기서만 했다.
- **[코드]** 소스 · 템플릿만 읽었고 실제로 실행해 보지 않았다.
- **[사용자 확인 필요]** 브라우저에서 직접 조작해야 해서 확인하지 못했다.

[복사본]의 요청은 Django 테스트 클라이언트라서 CSRF 검사와 JS 동작은 확인하지 않았다. 그 부분은 [사용자 확인 필요]로 남겼다.

## 기능 표

### 홈 · 메뉴 · 공통 화면

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 홈 | `/` | 홈을 연다 | HTTP 200. 제목 `Welcome to the Wagtail Bakery!`, 소개 문구와 `Learn more about Wagtail` 버튼(`/about/`), 대표 섹션 3개가 나온다: Breads(Anadama · Anpan · Appam · Arepa) · Locations(Hof · Reykjavik · Vik) · Blog(최신 글들). 푸터에 `Copyright The Wagtail Bakery, 2019 …` 문구 | `base/models.py`(HomePage `featured_section_1~3`), `templates/base/home_page.html` | [서버] [복사본] |
| 위 메뉴 | 모든 화면의 머리 | 메뉴 항목 클릭 | 항목은 Breads · Locations · Blog · Gallery · Contact Us · About 여섯 개이고 각각 `/breads/` `/locations/` `/blog/` `/gallery/` `/contact-us/` `/about/`로 이동, 모두 HTTP 200. 메뉴는 홈 아래 자식 중 "메뉴에 표시"가 켜진 live 페이지에서 만들어진다 | `base/templatetags/navigation_tags.py`(`top_menu`), `templates/tags/top_menu.html`, DB `show_in_menus=1` 6건 | [서버] [복사본] [코드] |
| 모바일 메뉴 ☰ | 좁은 창의 ☰ 단추 | 단추 클릭 | 마크업에는 `navbar-toggle`(`data-toggle="collapse"` `data-target="#main-navigation"`)와 `collapse navbar-collapse` 메뉴가 있다. 실제로 열리고 닫히는 동작은 확인하지 못했다. 동작은 jQuery 1.12.4 + bootstrap.js 3.3.7에 기댄다 | `templates/includes/header.html:8,23`, `templates/base.html:42-43` | [서버](마크업만) [사용자 확인 필요] |
| 하위 드롭다운 메뉴 | 메뉴 항목에 하위 메뉴가 있을 때 | 항목의 ▼ 클릭 | 코드에 `show_dropdown` 분기가 있다. 이 데이터에서 하위 메뉴가 있는 항목이 실제로 있는지는 확인하지 못했다 | `navigation_tags.py:has_menu_children`, `templates/tags/top_menu.html:7` | [코드] [사용자 확인 필요] |
| 빵부스러기(breadcrumbs) | 하위 페이지 상단 | — | 깊이 3 이상 페이지에서 홈부터의 경로를 보여 준다 (깊이 2 이하는 비어 있음) | `navigation_tags.py:breadcrumbs`, `templates/tags/breadcrumbs.html` | [코드] |
| 머리의 검색창 | 모든 화면의 머리 | 검색어 입력 후 전송 | 폼이 `/search`로 GET을 보내고, 서버가 `/search/?q=…`로 301 이동한다 (`/search?q=bread` → 301 → `http://127.0.0.1:8040/search/?q=bread`). 이동 응답만 확인했고 따라가지는 않았다(따라가면 검색 기록이 DB에 남는다) | `templates/includes/header.html:15`, `templates/search/search_box.html` | [서버](301만) [코드] |
| 푸터 문구 | 모든 화면의 아래 | — | 푸터 스니펫(`FooterText`)의 본문이 나온다. DB에 1건: `Copyright The Wagtail Bakery, 2019 … well bread.` | `navigation_tags.py:get_footer_text`, `templates/base/include/footer_text.html`, DB `base_footertext` 1건 | [서버] [복사본] |
| 일반 페이지 | `/about/` | 연다 | HTTP 200. 제목 `Demo Site!`로 시작하는 안내 글 | `base/models.py`(StandardPage), `templates/base/standard_page.html` | [서버] [복사본] |
| 갤러리 | `/gallery/` | 연다 | HTTP 200. 컬렉션을 골라 그 이미지를 격자로 보여 준다. 사진 11장: Breads 1~6 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread. 이 갤러리가 고른 컬렉션은 `Bakeries`(id 2)이고 그 컬렉션에 이미지가 11장 있다 | `base/models.py`(GalleryPage `collection`), `base/templatetags/gallery_tags.py`, `templates/tags/gallery.html` | [서버] [복사본] |
| 404 화면 | 없는 주소, 예 `/no-such-page/` | 연다 | HTTP 404. 개발 설정(`DEBUG=True`)이라 Django 기술 404 화면(URL 패턴 목록)이 나온다. 운영용 `404.html`은 `/test404/`(개발 전용)에서 HTTP 200으로 열린다 | `settings/dev.py:3`, `urls.py:47-48` | [복사본] [코드] |
| 500 화면 확인용 | `/test500/` | 연다 | HTTP 200 (템플릿만 보여 주는 개발 전용 주소) | `urls.py:47-48` | [복사본] [코드] |
| 사이트맵 | `/sitemap.xml` | 연다 | HTTP 200, `<loc>` 30개 (홈 · 빵 인덱스 + 빵 11 · 매장 인덱스 + 매장 6 · 블로그 인덱스 + 글 6 · 갤러리 · 문의 · About). 주소의 호스트는 DB 사이트 설정대로 `127.0.0.1:8000` | `urls.py:8,22`(`wagtail.contrib.sitemaps`), DB 사이트 | [복사본] |
| 파비콘 | `/favicon.ico` | 연다 | HTTP 302 → `/static/img/bread-favicon.ico` (개발 전용) | `urls.py:38-42` | [복사본] [코드] |

### 블로그 · 태그

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 글 목록 | `/blog/` | 연다 | HTTP 200. 글 6개가 `date_published` 내림차순: The Great Icelandic Baking Show(2019-03-21) · Desserts with Benefits(02-24) · Bread and Circuses(02-14) · The Joy of (Baking) Soda(02-08) · The Greatest Thing Since Sliced Bread(02-02) · Tracking Wild Yeast(2019-01-12). 쪽 나눔은 없다(`?page=2`도 HTTP 200, 같은 목록) | `blog/models.py:170-175`(`order_by('-date_published')`), `templates/blog/blog_index_page.html` | [서버] [복사본] |
| 태그 단추 | `/blog/` 위쪽 | 태그 클릭 | 단추 8개(`/blog/tags/<slug>`): baking · dessert · fermentation · fire · grain · sandwich · soda · yeast. 글에 붙은 태그만 나온다(정렬된 목록) | `blog/models.py:213-220`(`get_child_tags`), `templates/blog/blog_index_page.html:16-22` | [서버] [복사본] |
| 태그로 걸러 보기 | `/blog/tags/yeast/` | 태그 `yeast`를 누른다 | HTTP 200. 그 태그의 글만 남는다: Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda (3개). 태그별 글 수: yeast 3 · fermentation 2 · grain 2 · baking 1 · dessert 1 · fire 1 · sandwich 1 · soda 1 | `blog/models.py:181-198`(`tag_archive`), DB `blog_blogpagetag` | [서버] [코드] |
| 없는 태그 / 태그 루트 | `/blog/tags/nope/`, `/blog/tags/` | 주소를 입력 | 둘 다 HTTP 302로 `/blog/` 이동. 없는 태그는 이동 후 `There are no blog posts tagged with "nope"` 안내 메시지가 화면에 나온다(복사본에서 확인). 태그 루트는 메시지 없이 목록으로 간다 | `blog/models.py:181-192` | [서버](302) [복사본](메시지) |
| 글 상세 | `/blog/wild-yeast/` 등 6개 | 글 제목 클릭 | HTTP 200. 제목 · 부제 · 소개 · 대표 이미지 · 저자(이름과 사진) · 발행일 · 본문 · 그 글의 태그 링크가 나온다. 예) Tracking Wild Yeast: 저자 Roberta Johnson, 2019-01-12, 태그 yeast · fermentation. The Great Icelandic Baking Show: 저자 Lightnin' Hopkins, 태그 grain · fermentation | `blog/models.py:51-130`(BlogPage, `get_tags`), `templates/blog/blog_page.html` | [서버](목록) [복사본](상세) |
| 저자 연결 | 글 상세의 저자 | — | 글마다 저자(People 스니펫)를 연결하고(`BlogPeopleRelationship`, DB 8건) 사진 아바타를 보여 준다. People은 4명: Roberta Johnson · Olivia Ava · Lightnin' Hopkins · Muddy Waters | `blog/models.py:23-39`, `base/models.py:27-83`, DB | [복사본] [코드] |

### 빵

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 빵 목록 | `/breads/` | 연다 | HTTP 200. 빵 11개가 `first_published_at` 내림차순으로 나온다: Bolani · Black bread · Bhakri · Bazin · Bammy · Baguette · Bagel · Arepa · Appam · Anpan · Anadama. 쪽당 12개라 11개는 한 쪽(`?page=2` · `?page=abc`는 HTTP 200, 마지막 쪽 또는 1쪽으로 보정). 목록 항목에 원산지 · 종류가 보인다 | `breads/models.py:182-218`(정렬 · `Paginator(…, 12)`), `templates/breads/breads_index_page.html:27-31` | [복사본] [코드] |
| 빵 상세 | `/breads/anadama-bread/` 등 11개 | 빵 클릭 | 11개 모두 HTTP 200. 원산지 / 종류: Anadama = United States (New England) / Yeast bread · Anpan = Japan / Sweet bun · Appam = India (Kerala), Sri Lanka / Varies widely · Arepa = South America (Northern) / Cornbread · Bagel = Polish/Ashkenazi Jewish / Yeast bread · Baguette = France / Yeast bread · Bammy = Jamaica / Flatbread · Bazin = Libya / Unleavened bread · Bhakri = India, Pakistan / Unleavened Flatbread · Black bread = Scandinavia / Rye bread · Bolani = Afghanistan / Flatbread. 원산지는 여러 개를 모두 보여 준다 | `breads/models.py:86-147`, `templates/breads/bread_page.html:32-43` | [복사본] (출력 자체는 [서버]에서 Anadama · Appam 확인) |
| 재료 목록 | 빵 상세 | — | 템플릿에 재료 목록 분기가 있고(`page.ingredients.all`), DB에 재료가 5개 있다. 복사본 응답에서 어느 빵에 재료가 나오는지는 따로 확인하지 않았다 | `templates/breads/bread_page.html:44-51`, DB `breads_breadingredient` 5건 | [코드] |

### 매장

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 매장 목록 | `/locations/` | 연다 | HTTP 200. 매장 6곳이 제목순: Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik. **주소(slug)와 제목이 어긋나 있다**: `new-york`=Hof · `london`=Vik · `wellington`=Selfoss (나머지는 같음: `akranes` `hofn` `reykjavik`) | `locations/models.py:114-118`(`order_by('title')`), DB | [서버] [복사본] |
| 영업시간 | `/locations/london/`(Vik), `/locations/reykjavik/` | 매장 클릭 | HTTP 200. `Opening hours`에 요일별 시간, 쉬는 날은 `Closed`. Vik: MON 6 a.m.–8 p.m. · TUES 5–9 p.m. · WED 8 a.m.–6 p.m. · THUR 7 a.m.–7 p.m. · FRI Closed · SAT 7 a.m.–7 p.m. · SUN 9 a.m.–noon. Reykjavik: MON 9 a.m.–6 p.m. · TUES 9 a.m.–8 p.m. · WED 6 a.m.–6 p.m. · THUR 9 a.m.–10 p.m. · FRI 9 a.m.–6 p.m. · SAT 9 a.m.–1 p.m. · SUN Closed. 요일별 행은 매장마다 7개(전체 42행) | `templates/locations/location_page.html:42-55`, DB `locations_locationoperatinghours` 42건 | [서버] |
| 영업 상태 문구 | 매장 상세 | — | 서버 시각(시간대 없음)과 영업시간을 비교해 `This location is currently open` 또는 `Sorry, this location is currently closed`를 보여 준다. 시각을 고정한 복사본 확인: **월 10:00** → 6곳 모두 open · **월 03:00** → 모두 closed · **금 10:00** → Vik만 closed, 나머지 5곳 open · **일 23:00** → 모두 closed. (8040 서버에서는 확인한 시각에 Reykjavik · Vik이 closed) | `locations/models.py:184-197`(`datetime.now()`), `templates/locations/location_page.html:22-25` | [복사본](시각 고정) [서버](현재 시각 1회) |
| 주소 · 지도 | 매장 상세 | — | 주소(예: Vik = `Klettsvegi 1, 870 Vík, Iceland`)와 지도 영역이 나온다. 지도는 `lat_long`과 `GOOGLE_MAP_API_KEY`(`settings/base.py:176`)로 외부 Google 지도 스크립트를 부른다. 지도가 실제로 그려지는지는 확인하지 못했다(외부 인터넷 · 키 필요) | `locations/models.py:201-206`, `templates/locations/location_page.html` | [코드] [사용자 확인 필요] |

### 검색

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 검색 | `/search/?q=bread` | 검색어 입력 | HTTP 200. 결과 6개: Bagel · Black bread(빵) · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread(글). 결과 앞에 `Blog post:` / `Location:` / `Bread` 라벨이 붙는다. 대소문자 무시(`BREAD`도 같은 6개) | `search/views.py`, `templates/search/search_results.html` | [서버](`bread` 1회) [복사본] |
| 다른 검색어 | `/search/?q=…` | — | `reykjavik` → 매장 1개(`/locations/reykjavik/`) · `yeast` → 글 1개(Tracking Wild Yeast) · `a` → 글 5개 · **`london` → 결과 0개(`No results found`)** · `zzzz` → 0개. `london`은 매장 주소(slug)에만 있고 제목 · 본문 색인에 없어서 검색되지 않는다 | 복사본 응답 | [복사본] |
| 빈 검색 | `/search/` 또는 `?q=` | 검색어 없이 연다 | HTTP 200, `You didn't search for anything!` | `templates/search/search_results.html` | [서버] [복사본] |
| 쪽 나눔 | `?page=N` | — | 쪽당 10개. `?page=2`는 HTTP 200(범위를 넘으면 마지막 쪽). 결과가 10개를 넘는 검색어는 이 데이터에서 찾지 못했다 | `search/views.py:48-54` | [복사본](`page=2` 응답) [사용자 확인 필요](10개 초과 결과) |
| 검색 기록 (DB에 씀) | 검색할 때마다 | — | 검색어가 있으면 `Query.get(…)`/`add_hit()`로 DB에 검색어와 일별 조회 수를 기록한다. 복사본에서 `reykjavik` · `yeast` · `zzzz` · `a`를 검색하자 기록이 4개 늘었다 (`london` · `bread`는 이미 있던 항목). 서버 DB는 이 문서 때문에 늘린 것이 아니다(앞서 `bread` 1건만 기록됨, `notes/keep.md` 0번) | `search/views.py:38-41`, 복사본 `wagtailsearch_query` | [복사본] [코드] |
| 검색 대상 | — | — | DB 검색은 글 · 빵 · 매장 세 모델만 대상으로 하드코딩돼 있다. 스니펫 · 일반 페이지 · 갤러리는 검색되지 않는다 | `search/views.py:26-36` | [코드] |

### 문의

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 문의 폼 열기 | `/contact-us/` | 연다 | HTTP 200. 폼(POST) 항목: Subject · Your Name · Your Email · Purpose(드롭다운: Comment · Question · Feedback) · Body — 전부 필수 | `base/models.py:330-365`(FormPage), `templates/base/form_page.html:27`, DB `base_formfield` 5건 | [서버] [복사본] |
| 빈 폼 제출 | 폼에서 아무것도 안 채우고 전송 | 전송 | HTTP 200으로 폼이 다시 나오고 `This field is required`가 보인다. 접수 기록 0건 늘고 메일 0통 | 복사본 응답 | [복사본] |
| 잘못된 이메일 제출 | 이메일에 `bad` 입력 후 전송 | 전송 | HTTP 200으로 폼이 다시 나오고 접수 기록은 늘지 않는다 | 복사본 응답 | [복사본] |
| 정상 제출 | 모든 항목을 채워 전송 | 전송 | HTTP 200으로 감사 화면(`Thanks!` / `We've received your message and will get back to you shortly.`)이 나오고, 접수 기록(`FormSubmission`)이 1건 늘고, 메일 1통이 만들어진다: 제목 `Contact message from Wagtail Demo site`, 받는 사람 `us@example.com`, 보내는 사람 `you@example.com`. 이 확인은 **복사본에서만** 했다(서버 DB는 건드리지 않음) | `templates/base/form_page_landing.html`, DB 폼 설정 | [복사본] |
| 브라우저에서 문의 보내기 | 폼 입력 후 전송 단추 | 전송 | 브라우저에서 CSRF 토큰을 포함해 전송했을 때의 동작은 확인하지 못했다. 8040 서버로 보내면 DB에 접수 기록 1건이 생기고 메일 본문이 서버 창에 출력된다 | `templates/base/form_page.html:27` | [사용자 확인 필요] |

### 외부 연동 API

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 페이지 목록 | `/api/v2/pages/` | JSON 요청 | HTTP 200. 최상위 키 `meta`, `items`. `meta.total_count` 30, 한 쪽 20개. 항목 키는 `id`, `meta`, `title`뿐. 항목 `meta` 키: `type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale` | `bakerydemo/api.py`, `urls.py:23`, `notes/baseline/api-pages-list.json` | [서버] |
| 종류별 · 상세 | `/api/v2/pages/?type=blog.BlogPage`, `/api/v2/pages/60/` | — | 블로그 글 6개(id 62 · 68 · 72 · 73 · 74 · 77). 홈 상세(id 60)의 `meta` 키: `type`, `detail_url`, `html_url`, `slug`, `show_in_menus`, `seo_title`, `search_description`, `first_published_at`, `alias_of`, `parent`, `locale`. `detail_url` · `html_url`은 `http://127.0.0.1:8000/…`(DB 사이트 설정) | `notes/baseline/api-pages-blogpage.json`, `api-pages-60-detail.json` | [서버] |
| 이미지 · 문서 목록 | `/api/v2/images/`, `/api/v2/documents/` | — | 이미지 `total_count` 37(한 쪽 20개), 문서 0. 요청 문서의 범위는 `/api/v2/pages/`이고 이 둘은 코드에서 발견한 추가 엔드포인트다 | `bakerydemo/api.py:14-16`, `notes/baseline/api-images-list.json`, `api-documents-list.json` | [서버] |
| API 시작 주소 | `/api/v2/` | 연다 | HTTP 404 (엔드포인트 목록 화면은 없다) | 응답 | [서버] [복사본] |
| 사용자 정의 필드 | — | — | 모델에 `api_fields`가 없어 응답에 본문 · 이미지 같은 필드는 없다 | 모델 파일에서 `api_fields` 없음 | [코드] |

### 코드에서 발견한 추가 기능 (요청 문서의 여덟 항목에 없음)

| 기능 | URL 또는 진입 방법 | 사용자가 하는 일 | 실제 결과 | 근거 | 확인 상태 |
|---|---|---|---|---|---|
| 문서 내려받기 | `/documents/<id>/<이름>` | 문서 링크 클릭 | `/documents/`만 열면 HTTP 404. 올려 둔 문서가 0개라 내려받을 파일이 없다 | `urls.py:18`(`wagtail.documents`), DB 문서 0건 | [서버] [복사본](`/documents/` 404) |
| 관리 화면 | `/admin/`, `/django-admin/` | 연다 | 둘 다 HTTP 302로 로그인 화면(`/admin/login/?next=/admin/`, `/django-admin/login/?next=/django-admin/`)으로 이동한다. 이 챌린지의 범위 밖이라 로그인 이후는 다루지 않았다. DB에 사용자 1명 | `urls.py:15,17`, DB `auth_user` | [복사본] |
| 디버그 도구 막대 | `/__debug__/` | — | `DEBUG=True`에서만 화면에 도구 막대가 붙는다. 주소 목록은 `urls.py`에 항상 등록돼 있다 | `urls.py:24`, `settings/base.py:66,78` | [코드] |
| 리다이렉트 관리 | 없는 주소 요청 시 | — | 미들웨어가 등록돼 있다. DB에 등록된 리다이렉트는 0건이라 동작을 볼 수 없다 | `settings/base.py:87`, DB `wagtailredirects_redirect` 0건 | [코드] |
| 예제 데이터 적재 | `manage.py load_initial_data` | — | 픽스처로 예제 사이트를 채우는 프로젝트 명령 (실행하지 않음) | `base/management/commands/load_initial_data.py` | [코드] |
| 다국어 설정 | — | — | `WAGTAIL_I18N_ENABLED = True`이지만 로케일은 `en` 하나뿐이라 언어 전환 화면은 없다 | `settings/base.py:189-191`, DB `wagtailcore_locale` 1건 | [코드] |

## 현재 데이터 기준값

값은 `bakerydemodb`를 읽기 전용으로 조회한 결과다 (2026-12-08). 복사본에서 쓴 변경은 이 값에 반영하지 않았다.

| 항목 | 값 |
|---|---|
| 페이지 (`wagtailcore_page`) | **31** (루트 1 + 사이트 페이지 30, 모두 live) — `/api/v2/pages/` `total_count` 30과 일치 |
| 이미지 (`wagtailimages_image`) | **37** — `/api/v2/images/` `total_count` 37과 일치 |
| 이미지 렌디션 | 55 |
| 문서 | 0 |
| 페이지 종류 | 홈 1 · 일반 1 · 갤러리 1 · 문의 폼 1 · 블로그 인덱스 1 · 블로그 글 6 · 빵 인덱스 1 · 빵 11 · 매장 인덱스 1 · 매장 6 |
| 스니펫 · 부속 | People 4 · FooterText 1 · 빵 재료 5 · 매장 영업시간 42행 · 블로그-저자 연결 8 · 태그 13개(글에 붙은 것 8개) |
| 문의 접수 기록 (`wagtailforms_formsubmission`) | 1건 (2019-02-15) |
| 검색 기록 (`wagtailsearch_query`) | 4행: chocolate · london · circus · bread (`bread`는 이 조사 중 8040 서버에 한 번 검색해서 생긴 행) |
| 검색 색인 (`wagtailsearch_indexentry`) | 72행 |
| 사이트 | `127.0.0.1:8000` (기본 사이트), 루트 페이지 60 |
| 컬렉션 | Root · Bakeries · Other · BreadPage Images |

## 확인 방법 요약

- 서버(8040): 페이지 · API GET, 응답 헤더, 프로세스 확인. 서버 DB는 `bread` 검색 1건 외에 바뀌지 않았다.
- 복사본: `bakerydemodb`를 `bakerydemodb.copy`로 복사해 설정 파일을 따로 두고 Django 테스트 클라이언트로 요청했다. 검색 기록 · 문의 접수 · 메일 같은 쓰기 동작과 시각 고정은 여기서만 했다. 스크립트와 복사본은 세션 임시 폴더에 있다.
- 읽기 전용 DB 조회: SQLite `mode=ro`.
- 코드: 소스와 템플릿 읽기.
