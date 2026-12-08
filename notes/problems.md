# 풀 문제 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

`notes/gap.md`에서 "올리기를 막는 것"과 "`notes/keep.md`의 기능을 깨뜨릴 수 있는 것"만 골랐다. 근거는 `gap.md`의 ID와 파일:줄이다. 이 문서는 정리만 했고 아무것도 고치지 않았다.

공통 전제: 원본 `.venv`, `bakerydemo/bakerydemodb`, `legacy-start` 태그는 건드리지 않는다. 올리기 전에 DB를 저장소 밖에 복사해 둔다 (교안: `Copy-Item bakerydemodb ..\bakerydemodb.before`).

## 풀 문제

### P-1. 목표 환경을 만들 수 없다 — 의존성 묶음과 Python 판
- **근거**: `requirements/base.txt:1,3,5`가 Django ≥4.0,<4.1 / wagtail ≥2.16,<2.17 / django-debug-toolbar <4로 묶여 있다. Wagtail 8.1은 Python ≥3.11 · Django ≥5.2를 요구한다 (gap A-1, A-3, A-4, B-1, B-2). 현재 `.venv`는 Python 3.10.22.
- **해결됐다고 볼 조건**: Python 3.12의 새 가상환경에 `wagtail==8.1.x`, Django 6.x가 에러 없이 설치되고, `requirements/`가 그 판 범위를 가리킨다. 원본 `.venv`는 그대로다.
- **검증 방법**: 새 가상환경의 Python으로 `-m pip list`에서 Python · Wagtail · Django 판 확인, `-m pip check`에서 충돌 없음.

### P-2. `wagtailfontawesome`가 새 판에서 서버를 막고 모든 화면을 깨뜨린다
- **근거**: `wagtail_hooks.py:2,10-11`이 제거된 `wagtail.core`와 `pkg_resources`를 가져오고, `fontawesome_css` 태그는 Django 6에서 제거된 `format_html()` 무인자 호출을 쓴다. 이 태그는 모든 화면이 공유하는 `templates/includes/head.html:30-31`에서 쓰인다 (gap B-3, B-4). 푸터 · 브레드크럼의 아이콘(`fa fa-github` 등)이 이 CSS에 기댄다 (`templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11`).
- **해결됐다고 볼 조건**: `INSTALLED_APPS`와 `head.html`에서 이 패키지가 빠지거나 대체돼서 서버가 뜨고, 홈 · 푸터 · 브레드크럼의 아이콘이 원본과 같은 모양으로 그려진다.
- **검증 방법**: 서버 시작 로그에 ImportError가 없다. `/`를 열어 푸터 · 브레드크럼 아이콘을 눈으로 확인 (**사용자 확인 필요**, 서버 응답만으로는 모양을 알 수 없다).
- **판단 필요**: 대체 방법 (FontAwesome CSS · 글꼴을 `static/`에 직접 넣기 / 유지되는 다른 패키지). 어느 쪽으로 할지는 정해 주세요.

### P-3. 제거된 Wagtail 모듈 · 패널 임포트 (앱 코드 · 설정)
- **근거**: `wagtail.core.*`, `wagtail.admin.edit_handlers`, `*ChooserPanel`, `StreamFieldPanel`은 5.0에서 제거됐다. 위치와 줄 번호는 gap B-5에 있다 (`base/blocks.py:3`, `base/models.py`, `blog/models.py`, `breads/models.py`, `locations/models.py`, `search/views.py:5`, `urls.py:9`, `navigation_tags.py:3`, `settings/base.py:60`).
- **해결됐다고 볼 조건**: 위 파일에 `wagtail.core` · `edit_handlers` · `*ChooserPanel` · `StreamFieldPanel`이 남아 있지 않고, `manage.py check`가 통과한다.
- **검증 방법**: `grep -rn "wagtail\.core\|edit_handlers\|ChooserPanel\|StreamFieldPanel" bakerydemo`가 마이그레이션(P-4) 외에는 결과 없음. 새 가상환경에서 `manage.py check` 통과.

### P-4. 마이그레이션 16개가 제거된 모듈을 가져온다
- **근거**: `bakerydemo/*/migrations`의 16개 파일이 `wagtail.core.blocks` · `wagtail.core.fields`를 가져온다 (gap B-6, 예: `base/migrations/0001_initial.py:8-9`).
- **해결됐다고 볼 조건**: `manage.py migrate --plan`이 임포트 오류 없이 계획을 보여 준다. 이미 적용된 마이그레이션의 의미(스키마)는 바뀌지 않는다.
- **검증 방법**: 새 가상환경에서 `manage.py makemigrations --check --dry-run`, `manage.py migrate --plan`. 실제 적용은 P-7에서 DB 복사본으로 한다.

### P-5. `wagtail.contrib.modeladmin`이 제거돼 서버가 뜨지 않는다
- **근거**: `settings/base.py:57`, `base/wagtail_hooks.py:1-2,72-73`, 6.0 제거 (gap B-7). 관리 화면은 범위 밖이지만 앱 등록이 남으면 서버 시작이 막힌다.
- **해결됐다고 볼 조건**: `modeladmin` 앱 등록이 없어지고(대체 패키지로 바꾸거나 스니펫으로 옮김) 서버가 뜬다. 관리 화면 동작은 요구하지 않는다.
- **검증 방법**: 서버 시작 · `manage.py check`에서 `modeladmin` 관련 오류가 없다.
- **판단 필요**: `wagtail-modeladmin` 외부 패키지를 추가할지, 스니펫 뷰셋으로 옮길지, 관리 메뉴 항목을 포기할지.

### P-6. 검색이 깨질 수 있다 — `Query` 위치와 검색 엔진 교체
- **근거**: `search/views.py:6`의 `wagtail.search.models.Query`는 `wagtail.contrib.search_promotions`로 옮겨졌다 (gap B-8). 7.2부터 검색은 `modelsearch`가 처리해, 같은 DB · 설정에서 같은 결과가 나오는지 확인이 필요하다 (gap C-2, C-3).
- **해결됐다고 볼 조건**: `/search/?q=bread`가 원본과 같은 6개(Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread)를 낸다. `/search/`(q 없음)는 `You didn't search for anything!`을 낸다. 기존 검색 기록 4건이 남아 있다.
- **추가 기준값** (`docs/features.md` 복사본 확인): `q=reykjavik` → 매장 1개 · `q=yeast` → 글 1개 · `q=a` → 글 5개 · `q=london` → 0개(`No results found`) · `q=BREAD`는 `bread`와 같은 6개.
- **검증 방법**: 올린 DB 복사본으로 위 두 주소를 호출해 `keep.md` 값과 견준다. 색인을 다시 만들어야 하면 그 단계도 기록한다. 검색 GET은 DB에 쓰므로 실제 DB가 아니라 복사본에서 한다.

### P-7. StreamField 본문 데이터의 형식 변환과 DB 보존
- **근거**: 일곱 테이블의 `body` 열이 지금 `TEXT`이고, 새 판은 JSON 열을 쓴다 (gap C-1). 변환 마이그레이션이 31개 페이지 중 본문이 있는 페이지의 데이터를 바꾼다. taggit · modelcluster도 올라간다 (C-4).
- **해결됐다고 볼 조건**: 페이지 31 · 이미지 37이 그대로이고, 페이지의 제목 · slug · 발행일이 올리기 전과 같으며, 블로그 · 빵 · 매장 화면의 본문이 원본과 같게 나온다. 태그 8개와 태그별 글 수가 같다.
- **검증 방법**: DB 복사본에 마이그레이션을 적용한 뒤 `Page.objects.count()` · `Image.objects.count()`를 `keep.md` 1번 표와 견주고, `/blog/tags/yeast/`(3개) · 본문이 있는 페이지 몇 개를 열어 원본 화면과 견준다. 본문 비교를 얼마나 깊게 할지는 `keep.md`의 "데이터" 확인 항목에 달려 있다 (**판단 필요**).

### P-8. 외부 연동 API 응답이 달라질 수 있다
- **근거**: v2 API는 8.1에서 변경 없이 지원되지만 응답 키 · 값이 그대로인지는 올려 봐야 안다 (gap C-5). 현재 `meta.total_count`는 pages 30 · images 37 · documents 0이고, `detail_url`은 `127.0.0.1:8000`이다.
- **해결됐다고 볼 조건**: `/api/v2/pages/` · `/api/v2/pages/?type=blog.BlogPage` · `/api/v2/pages/60/` · `/api/v2/images/` · `/api/v2/documents/`가 `notes/baseline/`의 저장본과 항목 이름 · 값이 같다. 다른 값이 있으면 이유를 `notes/decisions.md`에 적는다.
- **검증 방법**: 올린 서버에서 같은 다섯 주소를 호출해 저장본과 JSON을 견준다.

### P-9. 테스트가 하나도 없다 (올리다 깨져도 알 수 없다)
- **근거**: 저장소에 테스트 파일이 없다 (`git ls-files | grep -i test` 결과 없음). 유지할 기능 여덟 항목이 테스트로 지켜지지 않는다.
- **해결됐다고 볼 조건**: `keep.md`의 확인된 줄마다 테스트가 있고, 원본에서 모두 통과한다. 테스트를 올리기 전에 커밋한다.
- **참고**: 테스트 후보와 기대값은 `docs/features.md`의 표(상태가 [복사본]인 줄은 이미 테스트 클라이언트로 확인한 값)에서 가져올 수 있다. 요청 여덟 항목 밖의 기능(머리 검색창 301, 사이트맵 30개, 갤러리 사진 11장, 빵 · 매장 목록 순서)도 같은 표에 있다.
- **검증 방법**: 원본 `.venv`에서 테스트를 돌려 모두 통과하고, 앱 코드에 일부러 버그를 넣었을 때 FAIL이 뜬다. 영업 상태는 시각을 고정하고, 검색은 기록 쓰기를 감안해 테스트 DB를 쓴다.

## 풀지 않는 항목 (이유와 함께)

| 항목 | 이유 |
|---|---|
| C-10 jQuery · bootstrap.js 걷어내기 | 올리는 것 자체로는 깨지지 않는다 (추측). 요청은 "기능이 그대로"이고, JS 교체는 별개 작업이다. 하게 되면 ☰ 메뉴를 다시 확인해야 한다. |
| C-8 `classname="full"` 무시 | 오류 없음, 관리 화면에서만 의미가 있다. |
| C-9 `USE_L10N` · production의 `STORAGES` | 개발 서버에서는 오류가 아니다. production 설정은 범위 밖. |
| C-6 영업 상태 · C-7 문의 폼 · C-11 템플릿 태그 | 따로 고칠 것이 없다고 본다 (추측). P-9의 테스트와 P-3 이후 실행으로 확인한다. |
| B-9 `BASE_URL` | 알림 메일에만 영향. 올리면서 대체 설정을 확인하되 별도 문제로 세우지 않았다. |
| D 항목 (production · Dockerfile · Elasticsearch) | 범위 밖. |

## 사용자 판단이 필요한 것

1. **P-2**: FontAwesome을 어떻게 대체할지
2. **P-5**: modeladmin을 외부 패키지로 유지할지, 스니펫으로 옮길지, 포기할지
3. **P-7**: "데이터가 그대로"의 기준을 개수로 할지, 제목 · 본문까지 할지

## 요청 여덟 항목과 문제의 대응

| 요청 항목 | 문제 |
|---|---|
| 메뉴 | P-1, P-2, P-3, P-9 |
| 블로그 | P-3, P-7, P-9 |
| 빵 | P-3, P-7, P-9 |
| 매장 | P-3, P-7, P-9 |
| 검색 | P-3, P-6, P-9 |
| 문의 | P-3, P-9 |
| 외부 연동 API | P-8 |
| 데이터 | P-4, P-7 |
