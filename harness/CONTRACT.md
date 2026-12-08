# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

올리기가 끝났다고 말하려면 이 문서의 「완료 기준」이 모두 참이어야 한다. 이 문서는 올리기 **전에** 쓴다. 판단 기준은 업무 규칙이 아니라 **원본 앱이 실제로 내는 결과**다(`notes/keep.md` · `docs/features.md` · `notes/baseline/`).

- 요청: `notes/request.md` · 지킬 기능 기록: `notes/keep.md` · 기능 일람: `docs/features.md` · 막는 것: `notes/gap.md` · 풀 문제: `notes/problems.md`
- 기준점 태그(사람이 단다): `legacy-start`(원본, 이미 있음) · `harness-base`(3부 끝: 이 하네스) · `tests-base`(4부 기능 고정 끝: 돌아올 기준점). 태그는 이동하거나 덮어쓰지 않는다.
- 이 문서는 `tests-base`를 달기 전까지 테스트 구현에 맞춰 보완한다. 그 뒤에는 「문제 기록」 절만 고친다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 | 3부(이 문서) | Claude가 쓰고 내가 읽고 판단 |
| 유지할 기능 표의 「테스트」 칸 · 비교표 | 4부 기능 고정 | `feature-tests` 스킬 |
| 문제 기록 | 4부 올리기 중 문제마다 | `analyze-cause` 스킬 |

## 1. 목표

| | 원본(지금) | 목표(올린 뒤) | 확인 |
|---|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12.x (`.venv312`) | `.\.venv312\Scripts\python.exe --version` |
| Django | 4.0.10 | 6.x | 설치된 판 목록 |
| Wagtail | 2.16.3 | 8.1.x | 설치된 판 목록 |

- 올리기는 새 가상환경 `.venv312`에서 한다. 원본 `.venv`는 그대로 둔다.
- 목표 판의 근거: Wagtail 8.1은 Python ≥3.11 · Django ≥5.2를 요구하고 Django 5.2 · 6.0 · 6.1을 지원한다(PyPI `wagtail 8.1`). Django 6.0은 Python ≥3.12다.

## 2. 유지할 기능 — 어떤 검사로 지키나

번호(F1 …)는 「기능 한 줄 → 테스트(`test_f1_…`) → 검사 출력」을 잇는 고리다. 「출처」는 `notes/keep.md`의 절이다. `keep.md`에 없고 `docs/features.md`에만 있는 기능은 F9 · F10으로 따로 두었다(포함할지는 사람이 정한다).

테스트는 `bakerydemo/base/fixtures/bakerydemo.json`(페이지 31 · 이미지 37)으로 채운 **테스트 DB**에서 돌린다. 실제 DB(`bakerydemodb`)에는 쓰지 않는다. 기대값 파일은 `tests/expected/`에 둔다(권한으로 막혀 있다).

| 번호 | 기능 (사람이 읽는 이름) | 출처 | 검사 (자동 테스트가 보는 것) | 기대값 (원본에서 관찰) | 사용자 확인 필요 | 테스트 |
|---|---|---|---|---|---|---|
| F1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다 | keep.md 「메뉴」 | `/` 응답에 제목 `Welcome to the Wagtail Bakery!`. 메뉴 링크 6개가 열린다. ☰ 단추의 마크업(`navbar-toggle`, `data-target="#main-navigation"`, `collapse navbar-collapse`)이 그대로 있다 | 메뉴 항목 Breads · Locations · Blog · Gallery · Contact Us · About → `/breads/` `/locations/` `/blog/` `/gallery/` `/contact-us/` `/about/`, 모두 HTTP 200 | ☰ 단추를 눌러 열리고 닫히는 동작(좁은 창), 하위 드롭다운이 열리는 항목이 있는지 — 테스트로는 만들 수 없다 | (4부) |
| F2 | 블로그: 글 목록 순서, 태그로 걸러 보기 | keep.md 「블로그」 | `/blog/`의 글 순서. 태그 단추 8개. `/blog/tags/yeast/`의 글 3개. 태그별 글 수. `/blog/tags/nope/` → 302 `/blog/` + 안내 메시지 | 순서: Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → Joy of (Baking) Soda → Sliced Bread → Tracking Wild Yeast. yeast 3 · fermentation 2 · grain 2 · baking · dessert · fire · sandwich · soda 각 1. 안내 문구 `There are no blog posts tagged with "nope"` | — | (4부) |
| F3 | 빵: 빵마다 원산지와 종류가 보인다 | keep.md 「빵」 | `/breads/`의 빵 11개와 순서(발행일 내림차순). 11개 상세의 원산지 · 종류 | Anadama = United States (New England) / Yeast bread · Appam = India (Kerala), Sri Lanka / Varies widely · … 전체 11개는 `docs/features.md` 빵 상세 줄. **목록 순서는 Bolani → … → Anadama** (`keep.md` 4절 정정) | — | (4부) |
| F4 | 매장: 영업시간과 영업 상태 문구가 보인다 | keep.md 「매장」 | 매장 6곳과 제목순 목록. slug와 제목의 어긋남. 요일별 영업시간 · `Closed`. 영업 상태는 **시각을 고정**해 월 10:00 · 월 03:00 · 금 10:00 · 일 23:00를 모두 확인 | 제목순: Akranes → Hof → Höfn → Reykjavik → Selfoss → Vik. `new-york`=Hof · `london`=Vik · `wellington`=Selfoss. 월 10:00 6곳 open · 월 03:00 모두 closed · 금 10:00 Vik만 closed · 일 23:00 모두 closed. 문구 `This location is currently open` / `Sorry, this location is currently closed` | 8040 서버의 브라우저에서 영업 중 문구가 실제로 나오는지, 지도가 그려지는지 | (4부) |
| F5 | 검색: 맞는 글 · 빵 · 매장이 나온다 | keep.md 「검색」 | `q=bread` 6개. `q=reykjavik` 1개, `q=yeast` 1개, `q=a` 5개, `q=london` 0개, `q=BREAD`는 `q=bread`와 같음. `q` 없음 → `You didn't search for anything!`. `?page=2` → 200. 검색이 기록을 남기는 부분은 테스트 DB에서만 | `q=bread`: Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread. 결과 앞 라벨 `Blog post:` / `Location:` / `Bread` | 결과가 10개를 넘는 검색어의 실제 두 번째 쪽 | (4부) |
| F6 | 문의: 문의를 보내면 감사 화면이 뜬다 | keep.md 「문의」 | `/contact-us/` 폼 항목 5개. 빈 제출 → `This field is required`와 접수 0건. 정상 제출 → 감사 문구, 접수 +1, 메일 1통(제목 `Contact message from Wagtail Demo site`, 받는 사람 `us@example.com`, 보내는 사람 `you@example.com`) | 항목: Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body, 전부 필수. 감사 문구 `Thanks!` · `We've received your message and will get back to you shortly.` | 브라우저에서 CSRF 토큰을 포함해 전송했을 때의 동작 (8040으로 보내면 DB에 접수 1건) | (4부) |
| F7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값 | keep.md 「외부 연동 API」 | 응답 키(`meta` · `items`, 항목 키 `id` · `meta` · `title`, `meta` 키)와 값을 `notes/baseline/`의 원문과 견준다. `total_count` · `?type=blog.BlogPage` · `/api/v2/pages/60/` · 이미지 · 문서 | pages `total_count` 30(한 쪽 20개) · blog 6 · images 37 · documents 0. `detail_url`은 `http://127.0.0.1:8000/…`. 사용자 정의 필드 없음 | — | (4부) |
| F8 | 데이터: DB의 페이지와 이미지 | keep.md 「데이터」 | 올린 DB 복사본에서 페이지 수 · 이미지 수 · 제목 · slug · 발행 여부 · 페이지 종류별 수. 블로그 · 빵 · 매장의 본문이 화면에 같은 글자로 나온다 | 페이지 31(루트 포함, 모두 live) · 이미지 37 · 문서 0. 종류: 홈 1 · 일반 1 · 갤러리 1 · 폼 1 · 블로그 인덱스 1 · 글 6 · 빵 인덱스 1 · 빵 11 · 매장 인덱스 1 · 매장 6 | "그대로"를 개수만으로 볼지 본문까지 볼지 정해야 한다 (`notes/problems.md` P-7) | (4부) |
| F9 | 공통 화면: 갤러리 · About · 사이트맵 · 404 · 파비콘 | docs/features.md (keep.md에 없음) | `/gallery/` 사진 11장, `/about/` 200, `/sitemap.xml` `<loc>` 30개, 없는 주소 404, `/favicon.ico` → 302 | `/gallery/` 컬렉션 Bakeries 이미지 11장. `/favicon.ico` → `/static/img/bread-favicon.ico` | — | (4부) |
| F10 | 머리 검색창 | docs/features.md (keep.md에 없음) | `/search?q=bread` → 301 `/search/?q=bread` | 301 | — | (4부) |

## 3. 완료 기준 — 내가 돌릴 명령과 기대 결과

「4부」 열은 그 단계에서 처음 돌릴 수 있다는 뜻이다. 명령은 `bakerydemo` 폴더의 Windows PowerShell에서 한 줄씩 친다. 이 PC는 느려서 한 명령이 1~2분 걸릴 수 있다.

| # | 하는 일 | 명령 | 기대 결과 | 언제 |
|---|---|---|---|---|
| C1 | 목표 Python | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.x` | 4부 |
| C2 | 설치된 판 | `py -3.12 ..\setup\kituv.py pip list -p .venv312` | wagtail `8.1.x` · django `6.x` | 4부 |
| C3 | 의존성 충돌 없음 | `py -3.12 ..\setup\kituv.py pip check -p .venv312` | 충돌 없음 | 4부 |
| C4 | Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` | `System check identified no issues` | 4부 |
| C5 | 모델 · 마이그레이션 일치 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `No changes detected` | 4부 |
| C6 | 원본에서 기능 고정 | `.\.venv\Scripts\python.exe manage.py test` | `Ran N tests … OK` (N은 `tests-base` 때 확정한 개수) | 4부 기능 고정 |
| C7 | 올린 뒤 같은 테스트 | `.\.venv312\Scripts\python.exe manage.py test` | `Ran N tests … OK` — C6과 **같은 N** | 4부 완료 |
| C8 | 테스트 · 기대값이 그대로 | `git diff tests-base --stat -- tests notes/baseline` | 출력이 비어 있다 | 4부 완료 |
| C9 | 원본 가상환경이 그대로 | `py -3.12 ..\setup\kituv.py pip list -p .venv` | `..\setup\lock-2022.txt`의 38개와 같다 (wagtail 2.16.3 · django 4.0.10 …) | 지금도 가능 |
| C10 | 실제 DB가 그대로(올리기 전 복사본과 견줌) | 아래 「DB 수 확인」 | 페이지 31 · 이미지 37 (원본 · 복사본 · 올린 복사본 모두) | 4부 |
| C11 | 기준점과 결과가 커밋 | `git status` · `git log --oneline` · `git tag --list` | 변경 없음, 커밋 · 태그에 `legacy-start` `harness-base` `tests-base`가 있다 | 4부 완료 |
| C12 | 사용자 확인 필요 항목 | 이 문서 2번 표의 「사용자 확인 필요」 칸 | 사람이 브라우저에서 확인하고 `notes/`에 결과를 적는다 | 4부 완료 |

DB 수 확인(읽기 전용, 파일 경로를 확인할 DB로 바꾼다):

```
.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('file:bakerydemodb?mode=ro', uri=True); print(c.execute('select count(*) from wagtailcore_page').fetchone()[0], c.execute('select count(*) from wagtailimages_image').fetchone()[0])"
```

기대 출력: `31 37`. (이 명령은 `python -c`라서 Claude가 실행할 때마다 확인 창이 뜬다.)

완료 조건 넷(교안 1부)과의 대응: 판 번호 = C1~C3 · 기능 그대로 = C6~C8, F1~F10 · API와 DB 그대로 = F7 · F8, C10 · 기준점과 결과 커밋 = C11.

## 4. 변경 범위

### 고쳐도 되는 것 (문제마다 `analyze-cause`가 정한 「바꿀 파일」 안에서만, 고칠 때마다 확인 창이 뜬다)

- `requirements/base.txt` (필요하면 `requirements.txt`) — 의존성 범위를 목표 판으로 (P-1)
- `bakerydemo/settings/*.py` — `INSTALLED_APPS`의 `wagtail.core`→`wagtail`, `modeladmin`, `wagtailfontawesome`, `BASE_URL` 등 (P-2, P-3, P-5)
- `bakerydemo/**/models.py` · `blocks.py` · `wagtail_hooks.py` · `urls.py` · `api.py` · `search/views.py` · `base/templatetags/*.py` — 제거된 임포트 · 패널 교체 · `Query` 위치 (P-3, P-5, P-6)
- `bakerydemo/*/migrations/*.py` — **임포트 경로만**(`wagtail.core.*`→`wagtail.*`)과 StreamField 변환에 필요한 새 마이그레이션 추가. 이미 적용된 마이그레이션의 스키마 의미는 바꾸지 않는다 (P-4, P-7)
- `bakerydemo/templates/` — FontAwesome 대체에 필요한 최소 변경 (P-2)
- `bakerydemo/static/` — FontAwesome을 직접 넣기로 정했을 때만 (P-2, 사람이 정한다)
- `tests/` (4부에서 만든다. 기준점 뒤에는 고치지 않는다)
- `notes/` · `docs/` · 이 문서의 「문제 기록」

### 고치면 안 되는 것

| 대상 | 이유 | 지키는 방법 |
|---|---|---|
| `tests/` 이후의 테스트 · `tests/expected/` | 기대값을 고치면 버그까지 정답이 된다 | `tests/expected/`는 `deny`. 나머지 테스트는 `ask` + C8 |
| `notes/baseline/` | 원본 API 응답 저장본 | `deny` |
| `.venv/` (원본 가상환경) | 기준점이 되는 원본 실행 환경 | `.venv`에 대한 `pip` 명령과 편집은 `deny`. C9로 확인 |
| `bakerydemodb`(저장소 맨 위) · `..\bakerydemodb.before` | 원본 데이터 | 삭제 · 이동은 `deny`, `migrate` · `update_index`는 `ask`. 올리기 전 사람이 복사본을 만든다. C10으로 확인 |
| `bakerydemo/base/fixtures/` · `bakerydemo/media/` | 원본 예제 데이터 · 이미지 | `deny` |
| `harness/CONTRACT.md`의 「문제 기록」 밖 | 기준점 뒤 기준 변경 금지 | 규칙(CLAUDE.md) + `git diff` |
| `git commit` · `tag` · `push`, `reset` · `clean` · `restore` · `checkout` | 기준점 보호 | `deny` |
| `bakerydemo/static/js/*`의 jQuery · Bootstrap 걷어내기 | 올리는 것 자체로는 깨지지 않는다(`notes/gap.md` C-10, 추측). 별도 작업이다 | 규칙. 하게 되면 ☰ 메뉴를 다시 확인 |
| production 배포 설정(`Dockerfile` · `runtime.txt` · `Procfile` · `requirements/production.txt` · `settings/production.py`) | 범위 밖(`notes/gap.md` D) | 규칙. 사람이 범위에 넣으면 이 표를 고친다 |
| 관리 화면(`/admin/`) 기능 | 범위 밖. 서버가 뜨는 데 걸리는 부분만 다룬다 | 규칙 |

## 5. 비교표 — 4부 기능 고정에서 채운다

원본에서 돌린 결과와 기대값을 견주는 표다. 기능 고정 단계에서는 모두 「같다」여야 한다(원본에서 통과해야 한다).

| 번호 | 기대값 (관찰) | 원본에서 돌린 값 | 같나 |
|---|---|---|---|
| F1 ~ F10 | (4부에 채운다) | | |

## 6. 문제 기록 — 4부 올리기 중 `analyze-cause`가 문제마다 채운다

기준점 뒤에도 고쳐 적는 절이다(`git diff`의 범위 확인에서 이 절의 변경은 보지 않는다). 문제 목록과 해결 조건은 `notes/problems.md`에 있다.

| 문제 | 원인 | 추천 방법과 이유 | 바꿀 파일 | 건드리지 않을 파일 | 영향을 받는 기능(F) | 영향 요약 | 분석 |
|---|---|---|---|---|---|---|---|
| P-1 의존성 · Python | | | | | | | |
| P-2 wagtailfontawesome | | | | | | | |
| P-3 제거된 임포트 · 패널 | | | | | | | |
| P-4 마이그레이션 임포트 | | | | | | | |
| P-5 modeladmin | | | | | | | |
| P-6 검색 · Query | | | | | | | |
| P-7 StreamField · DB | | | | | | | |
| P-8 API 응답 | | | | | | | |
| P-9 테스트 없음 | | | | | | | |

## 7. 사람이 정할 것 (4부 전에)

1. P-2: FontAwesome을 어떻게 대체할지 (직접 넣기 / 유지되는 패키지)
2. P-5: modeladmin을 외부 패키지(`wagtail-modeladmin`)로 유지할지, 스니펫으로 옮길지, 포기할지
3. P-7 · F8: "데이터가 그대로"를 개수로만 볼지, 제목 · 본문까지 볼지
4. F9 · F10을 유지할 기능에 넣을지 (`keep.md`에는 없다)
5. 올리기 전에 `Copy-Item bakerydemodb ..\bakerydemodb.before`로 DB를 복사해 둔다
