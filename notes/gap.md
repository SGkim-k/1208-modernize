# 차이 분석 — 지금 판(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22) → 목표(Wagtail 8.1 · Django 6 · Python 3.12)

작성일 2026-12-08. 이 문서는 조사만 했다. 패키지 설치, 앱 코드 수정, 실제 DB 변경은 하지 않았다.

**구분 표기**
- **확정** — 소스 줄, 설치된 패키지, 또는 공식 문서·PyPI 메타데이터에서 직접 확인했다.
- **추측** — 근거에서 추론했지만 실제로 올려 보기 전에는 모른다. 4부 테스트와 실행으로 확인해야 한다.

**근거 약어**
- `WR-x.y` = 공식 Wagtail 릴리스 노트 `https://docs.wagtail.org/en/stable/releases/x.y.html`
- `DJ-x.y` = 공식 Django 릴리스 노트 `https://docs.djangoproject.com/en/x.y/releases/x.y/`
- `PyPI:wagtail 8.1` = `https://pypi.org/pypi/wagtail/8.1/json`의 `requires_python`, `requires_dist`, `classifiers`
- `lock` = `../setup/lock-2022.txt`

## A. 목표 조합이 성립하는가

| ID | 내용 | 근거 | 구분 |
|---|---|---|---|
| A-1 | Wagtail 8.1은 Python ≥3.11, Django ≥5.2를 요구하고 Django 5.2 · 6.0 · 6.1과 Python 3.11~3.15를 공식 지원한다. 목표 "Wagtail 8.1 · Django 6 · Python 3.12" 조합은 성립한다. | PyPI:wagtail 8.1 (`requires_python >=3.11`, `Django>=5.2`, classifiers) | 확정 |
| A-2 | Django 6.0은 Python 3.12 이상만 지원한다. Python 3.12가 사실상 최소 조건이다. | DJ-6.0 ("supports Python 3.12, 3.13, 3.14") | 확정 |
| A-3 | Wagtail 8.1은 Python 3.10을 더 이상 지원하지 않는다. 현재 `.venv`는 3.10.22이므로 새 가상환경이 필요하다. | WR-8.1 ("Removed support for Python 3.10"), 설치된 Python 3.10.22 | 확정 |
| A-4 | Wagtail 8.1이 요구하는 의존성이 `lock`의 38개 목록과 크게 다르다. 올라가는 것: django-modelcluster 5.3→≥6.5, django-taggit 2.1.0→≥5.0, django-treebeard 4.7.1→≥4.8, djangorestframework 3.15.1→≥3.18, draftjs_exporter 2.1.7→≥7.3, willow 1.4.1→≥1.11, beautifulsoup4 4.9.3→≥4.13.3, django-filter 21.1→≥23.3. 새로 생기는 것: django-permissionedforms, django-ninja, pydantic, laces, django-tasks, modelsearch, swapper. 더 이상 필요 없는 것: l18n, html5lib, tablib, xlrd/xlwt/xlsxwriter. | PyPI:wagtail 8.1 `requires_dist` 대 `lock` | 확정 |
| A-5 | 올리는 순서에서 설치된 판 번호가 큰 폭으로 바뀌므로, 마이그레이션이 한 번에 통과하는지는 실제로 돌려 봐야 안다. 막히면 교안대로 기준점에서 나눠 올린다. | `lock`, DB의 wagtailcore 최신 마이그레이션 `0066` | 추측 |

## B. 설치를 막는 것

| ID | 막는 것 | 근거 | 구분 | 영향 기능 |
|---|---|---|---|---|
| B-1 | `requirements/base.txt`가 `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`로 묶여 있다. Wagtail 8.1은 `Django>=5.2`를 요구해 같은 설치 목록 안에서 의존성이 풀리지 않는다. | `requirements/base.txt:1,3`, PyPI:wagtail 8.1 | 확정 | 전부 |
| B-2 | `requirements/base.txt:5`의 `django-debug-toolbar>=3.2,<4` 제한. 최신 9.0.0은 Django ≥5.2를 요구하고 Django 6.0 · 6.1을 지원한다. 3.x · 4.x가 Django 6에서 도는지는 확인하지 못했다. | `requirements/base.txt:5`, PyPI:django-debug-toolbar 9.0.0 | 제한은 확정 · 3.x가 도는지는 추측 | 전부 (미들웨어에 항상 올라 있다: `settings/base.py:66,78`, `urls.py:5,24`) |
| B-3 | `requirements/base.txt:4`의 `wagtailfontawesome>=1.1.3,<1.2`. 최신판도 1.2.1(2020-01-20)이고 `wagtail>=1.4.0`만 선언한다. 이 패키지는 B-4의 이유로 Wagtail 8.1에서 로드되지 않는다. | `requirements/base.txt:4`, PyPI:wagtailfontawesome | 확정 | 전부 (B-4) |
| B-4 | 설치된 `wagtailfontawesome 1.1.4`의 `wagtail_hooks.py:2`가 `pkg_resources`를 가져오고, `:10-11`이 `from wagtail.core import hooks`에 실패하면 옛 `wagtail.wagtailcore`로 되돌아간다. `wagtail.core`는 Wagtail 5.0에서 제거돼서 두 임포트가 모두 실패한다. Wagtail은 시작할 때 모든 앱의 `wagtail_hooks`를 불러오므로 서버가 뜨지 않는다. 또 템플릿 태그 `fontawesome_css`가 인자 없이 `format_html(...)`을 부르는데, 이 호출 방식은 Django 6.0에서 제거됐다. 임포트를 고쳐도 `head.html`을 쓰는 모든 화면이 오류가 난다. (`lock`의 `setuptools==81.0.0` 주석도 이 패키지 때문에 `pkg_resources`가 필요하다는 뜻으로 읽힌다 — 추측.) 1.2.1 소스는 직접 열어 보지 않았다 — 1.1.4와 같다고 보는 것은 추측. | `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py:2,10-11`, `.../templatetags/wagtailfontawesome.py` (`format_html` 인자 없음), WR-5.0 ("modules wagtail.core … removed"), DJ-6.0 ("calling format_html() without passing args or kwargs is removed"), 앱: `settings/base.py:65`, `templates/includes/head.html:30-31` | 확정 (1.2.1 동일성은 추측) | 메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 모든 화면 (head를 공유) |
| B-5 | 앱 코드가 제거된 모듈을 가져온다. `wagtail.core.*`는 5.0에서 제거. `wagtail.admin.edit_handlers`, `wagtail.images.edit_handlers`, `wagtail.snippets.edit_handlers`, `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`도 5.0에서 제거. 위치: `base/blocks.py:3`, `base/models.py:8-14,16-17,19`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `blog/models.py:13-16,18`, `breads/models.py:7-11`, `locations/models.py:9-11,13`, `search/views.py:5`, `urls.py:9`. `settings/base.py:60`의 `'wagtail.core'`는 `'wagtail'`로 바뀐다. 패널 사용 줄: `base/models.py:14,19,60,129-130,253,261,265,320-321,356-357`, `blog/models.py:38,82-83,156`, `breads/models.py:127-128,174`, `locations/models.py:123,169-170`. 모델이 불러지지 않으면 URL도 열리지 않는다. | WR-3.0 (이름 바뀜: `wagtail.core.models`→`wagtail.models`, `edit_handlers`→`panels`, ChooserPanel→`FieldPanel`), WR-5.0 ("modules wagtail.core, wagtail.admin.edit_handlers … are removed", "field panel classes … removed") | 확정 | 전부 |
| B-6 | 마이그레이션 16개가 `wagtail.core.blocks`/`wagtail.core.fields`를 가져온다 (예: `base/migrations/0001_initial.py:8-9`). 제거된 모듈이라 `manage.py migrate`가 임포트에서 실패한다. | `grep -rln "wagtail.core" bakerydemo/*/migrations` = 16개 파일, WR-5.0 | 확정 | 전부 (DB 올리기) |
| B-7 | `wagtail.contrib.modeladmin`이 6.0에서 제거됐다. 외부 패키지 `wagtail-modeladmin`을 쓰거나 스니펫 뷰셋으로 옮겨야 한다. `settings/base.py:57`의 앱 등록, `base/wagtail_hooks.py:1-2,72-73`이 걸린다. 앱 등록이 남아 있으면 서버가 뜨지 않는다. 관리 화면(`/admin/`)은 범위 밖이지만 서버 시작 때문에 처리가 필요하다. 어느 쪽으로 옮길지는 판단 사항이다. | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,72-73`, WR-6.0 ("The wagtail.contrib.modeladmin app has been removed … wagtail-modeladmin") | 확정 | 전부 (시작), 관리 화면 |
| B-8 | `wagtail.search.models.Query`가 `wagtail.contrib.search_promotions`로 옮겨졌고 6.0에서 `wagtail.search`에서 사라졌다. `search/views.py:6`의 임포트가 실패한다. `search_promotions`는 이미 `INSTALLED_APPS`에 있다 (`settings/base.py:44`). | `search/views.py:6`, WR-5.0 ("Move models and forms for wagtailsearch.Query to wagtail.contrib.search_promotions"), WR-6.0 ("Query model moved to wagtail.contrib.search_promotions") | 확정 | 검색 |
| B-9 | `settings/dev.py:8`의 `BASE_URL`은 5.0부터 인식되지 않는다. 알림 메일의 기준 주소가 대체 설정(`WAGTAILADMIN_BASE_URL`)으로 옮겨진다. 이 설정이 없으면 메일 속 링크가 어긋날 수 있다. 대체 설정 이름은 공식 문서로 확인하지 못했다 — 이름은 추측. | `settings/dev.py:8`, WR-5.0 ("The BASE_URL setting is no longer recognized") | 제거는 확정 · 대체 설정 이름은 추측 | 문의 (알림 메일, 영향은 낮음) |

## C. 설치는 되지만 기존 기능을 깨뜨릴 수 있는 것

| ID | 위험 | 근거 | 구분 | 영향 기능 |
|---|---|---|---|---|
| C-1 | **StreamField 데이터 형식.** 지금 `body` 열은 일곱 테이블 모두 `TEXT`(문자열)다. Wagtail 5.0은 `use_json_field=True`와 `JSONField` 열로의 변환을 요구하고, 6.0부터는 이 인자가 필요 없고 항상 JSON을 쓴다. 변환 마이그레이션이 필요하고 31개 페이지 중 본문이 있는 페이지의 본문에 영향을 준다. 변환 중 본문이 손상되면 DB 데이터가 그대로이지 않다. 위치: `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`. | WR-3.0 ("use_json_field argument added to StreamField"), WR-5.0 ("StreamField definitions must include use_json_field=True"), WR-6.0 ("no longer requires use_json_field=True"), DB: `pragma table_info`에서 `body`가 `TEXT` | 요구 사항은 확정 · 이 DB의 변환 결과는 추측 | 블로그 · 빵 · 매장 · 데이터 (본문 렌더링) |
| C-2 | **검색 엔진 교체.** 7.2부터 검색이 외부 라이브러리 `modelsearch`로 바뀐다. 공식 설명은 "대부분의 프로젝트는 설정 변경이 필요 없다"이다. 이 프로젝트의 DB 검색 색인(`wagtailsearch_indexentry` 72행)이 올린 뒤에도 같은 결과를 내는지, 색인을 다시 만들어야 하는지는 올려 봐야 안다. 기준 결과는 `keep.md`의 `q=bread` 6개. `index.SearchField` 사용: `base/models.py:64-65`, `blog/models.py:92`, `breads/models.py:144`, `locations/models.py:161-162`. | WR-7.2 ("search mechanism is now handled by the external Django Modelsearch library … no configuration changes required to most existing projects"), `settings/base.py:179-181` | 이행 사실은 확정 · 이 프로젝트에서의 동작은 추측 | 검색 |
| C-3 | **검색 기록 DB.** 검색 GET이 `Query.get()`/`add_hit()`로 DB에 쓴다 (`search/views.py:38-41`). 올린 뒤 이 테이블 · 데이터(`wagtailsearch_query` 4행)가 새 위치에서 이어지는지 확인해야 한다. 이동 여부와 테이블 이름은 확인하지 못했다. | `search/views.py:38-41`, WR-5.0 | 추측 | 검색 · 데이터 |
| C-4 | **taggit · modelcluster 올림.** 태그 라이브러리가 2.1.0 → ≥5.0, modelcluster 5.3 → ≥6.5로 올라간다. 태그 마이그레이션이 추가되고 `ClusterTaggableManager`(`blog/models.py:74`) 동작이 바뀔 수 있다. 태그 URL은 `tag.slug`를 쓰며 (`blog/models.py:118-122`), 기준은 `keep.md`의 태그 8개 · 태그별 글 수. | PyPI:wagtail 8.1 `requires_dist`, `lock`, WR-4.0 ("django-taggit … needs to be updated") | 추측 | 블로그 |
| C-5 | **API v2 응답 형식.** v2 API는 8.1에도 있고 "변경 없이 지원"된다. 8.2부터 deprecation 경고가 뜬다. 이 프로젝트는 `api_fields`를 정의하지 않아 응답 키가 `id/meta/title` 뿐이다. 그래도 올리는 동안 `meta` 키가 늘거나 바뀌는지, 값(`detail_url`이 `127.0.0.1:8000`)이 같은지는 확인해야 한다. 기준: `notes/baseline/api-*.json`. | `bakerydemo/api.py`, WR-8.1 ("The v2 API is planned for deprecation … From Wagtail 8.2"), `notes/baseline/` | 현황은 확정 · 응답 변화 여부는 추측 | 외부 API |
| C-6 | **영업 상태 문구.** 영업 상태는 시간대 없는 `datetime.now()`와 요일별 시간 비교로 정한다 (`locations/models.py:184-197`). 올려도 코드 변경은 필요 없을 것으로 보이지만, Django 6의 `USE_TZ`와 DB의 시각 필드 처리가 달라지지 않는지 시각을 고정해 확인해야 한다. | `locations/models.py:184-197`, `settings/base.py:154` (`USE_TZ=True`) | 추측 | 매장 |
| C-7 | **문의 폼.** `AbstractEmailForm`과 `AbstractFormField`는 `wagtail.contrib.forms.models`에서 계속 쓰인다 (`base/models.py:18`). 8.0은 `submissions_list_view_class` 방식을 바꿨지만 이 프로젝트는 쓰지 않는다. 메일 발송은 개발 설정의 콘솔 백엔드(`settings/dev.py:5`). Wagtail 8.1은 Django 6.1의 `MAILERS` 설정을 우선하는데, 목표가 Django 6.0이면 영향이 없을 것으로 본다. | `base/models.py:18`, `settings/dev.py:5`, WR-8.0, WR-8.1 | 추측 | 문의 |
| C-8 | **패널의 `classname="full"`.** 4.0에서 지원이 사라져 무시된다. 오류는 나지 않고 관리 화면에서만 의미가 있다. | WR-4.0 ("removed support for the classname="full" customization to panels") | 확정 (오류 없음은 추측) | 관리 화면 (범위 밖) |
| C-9 | **설정 중 이미 제거된 항목.** `USE_L10N`(`settings/base.py:152`)은 Django 5.0에서 제거됐다. 값이 무시될 뿐 오류는 없을 것이다. `STATICFILES_STORAGE`/`DEFAULT_FILE_STORAGE`(`settings/production.py:92,101,110`)는 5.1에서 제거돼 `STORAGES`로 옮겨야 한다 (production 설정만 해당). | DJ-5.0 ("The USE_L10N setting is removed"), DJ-5.1 ("DEFAULT_FILE_STORAGE and STATICFILES_STORAGE settings is removed") | 제거는 확정 · 무해함은 추측 | 개발 서버는 영향 낮음 |
| C-10 | **화면 JS.** `jquery-1.12.4.min.js`, `bootstrap.min.js`, `html5shiv.min.js`, `respond.min.js`는 프로젝트의 `bakerydemo/static/js/`에 들어 있고 (`templates/base.html:42-43`, `templates/includes/head.html:46-47`), Wagtail · Django 버전과 무관하게 계속 로드된다. 모바일 메뉴 ☰는 이 JS에 기댄다 (`templates/includes/header.html:8,23`). 올리는 것 자체로는 깨지지 않는다 (추측). 이 JS를 걷어내는 일은 선택이고, 하게 되면 메뉴 열기 · 닫기를 반드시 다시 확인해야 한다. | `templates/base.html:42-43`, `templates/includes/header.html:8,23` | 추측 | 메뉴 |
| C-11 | **템플릿 태그.** `wagtailuserbar`(`base.html:1,8`), `wagtailcore_tags`, `wagtailimages_tags`(`image`), `Site.find_for_request`(`navigation_tags.py:17`)는 8.1에도 남아 있을 것으로 보인다. 직접 확인하지는 못했다. | 템플릿 `{% load %}` 목록 | 추측 | 전부 |

## D. 범위 밖이지만 알아 둘 것 (production 배포 설정)

- `requirements/production.txt:2` `elasticsearch==5.5.3`, `settings/production.py:54` `elasticsearch5` 백엔드: Elasticsearch 5·6 백엔드는 6.0에서 제거 (WR-6.0). 확정.
- `requirements/production.txt:5-15`의 uwsgi · psycopg2 `<3` · whitenoise `<5.1` · django-storages `<1.9` · boto3 1.9 · django-redis 5.2.0 등은 Django 6 · Python 3.12와의 호환을 확인하지 않았다 (추측). `uwsgi`는 Windows에서 설치되지 않는다.
- `Dockerfile:1` `python:3.9-slim`, `runtime.txt`의 `python-3.10.2`: 목표 Python 3.12와 맞지 않는다. 확정.

## E. 요청의 여덟 항목과 위험의 대응

| 요청 항목 | 관련 위험 |
|---|---|
| 메뉴 | B-3/B-4(head 공유), B-5, C-10(☰ JS), C-11 |
| 블로그 | B-5, C-1(본문), C-4(태그) |
| 빵 | B-5, C-1 |
| 매장 | B-5, C-1, C-6(영업 상태) |
| 검색 | B-8, C-2, C-3 |
| 문의 | B-5, C-7, B-9 |
| 외부 연동 API | C-5 |
| 데이터 | B-6, C-1, C-3, A-5 |
