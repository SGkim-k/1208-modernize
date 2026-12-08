# 개발 · 실행 · 검증 도구 일람

작성일 2026-12-08. 대상은 `C:\Users\82102\Desktop\1208\lab\modernize\bakerydemo`(2022-04-11 원본, 태그 `legacy-start`)이다.

- 명령 창은 Windows PowerShell이고 작업 위치는 `bakerydemo` 폴더다. 가상환경은 활성화하지 않고 앱 Python을 경로로 부른다.
- **이 문서를 쓰는 동안 실제 DB(`bakerydemodb`)에는 마이그레이션도 색인 재생성도 실행하지 않았다.** 아래 표의 "실행하지 않음" 표시가 붙은 명령은 이름과 용도만 정리한 것이다. DB를 바꾸는 명령은 복사본에서 먼저 돌린다 (`Copy-Item bakerydemodb ..\bakerydemodb.before`).
- 버전은 원본 `.venv`에 실제 설치된 값이다 (`.venv\Lib\site-packages\*.dist-info`, `pyvenv.cfg`, 실행 출력). 목표 버전은 3번 절에 따로 적었다.

## 0. 이 PC에서 확인한 환경

| 항목 | 값 | 확인 근거 |
|---|---|---|
| 앱 Python | 3.10.22 (MSC v.1944 64 bit) | `.\.venv\Scripts\python.exe --version`, `.venv\pyvenv.cfg` |
| 가상환경 | `bakerydemo\.venv` (uv 0.13.12가 만든 것, `include-system-site-packages = false`) | `.venv\pyvenv.cfg` |
| 가상환경의 Python 본체 | `lab\modernize\.tools\python\cpython-3.10-windows-x86_64-none` (→ `cpython-3.10.22-…` 연결) | `.venv\pyvenv.cfg` `home`, `Get-ChildItem ..\.tools\python` |
| 키트의 두 번째 Python | 3.12.16 (`..\.tools\python\cpython-3.12.16-windows-x86_64-none`) — 원본 앱은 쓰지 않는다. 새 가상환경을 만들 때 쓸 수 있다. | `..\.tools\python\…\python.exe --version`, `..\setup\kit.json` `python_new` |
| 시스템 Python | 3.12 (`C:\Users\82102\AppData\Local\Programs\Python\Python312\python.exe`), 3.13도 `py -0`에 보인다 | `..\.tools\state\tools.json`, `py -0` |
| 설치 도구 uv | 0.13.12 (`..\.tools\bootstrap\Scripts\uv.exe`) | `uv.exe --version` |
| git | 2.54.0.windows.1 — 저장소는 커밋 1개(`e6ce35a`), 태그 `legacy-start` | `git --version`, `git tag` |
| 서버(8040) | `.venv\Scripts\python.exe manage.py runserver 8040`로 켠 프로세스가 8040을 열고 있다 (아래 `features.md` 머리 참고) | `Get-NetTCPConnection -LocalPort 8040` |

## 1. 런타임 · 프레임워크 · DB · 프런트 (원본 `.venv` 기준)

| 도구 또는 명령 | 현재 버전 | 용도 | 실행 위치 | Windows PowerShell 명령 예시 | 확인 근거 |
|---|---|---|---|---|---|
| Python | 3.10.22 | 앱 런타임 | `bakerydemo` | `.\.venv\Scripts\python.exe --version` | `pyvenv.cfg` |
| Django | 4.0.10 | 웹 프레임워크 (뷰 · URL · ORM · 템플릿) | `bakerydemo` | `.\.venv\Scripts\python.exe -c "import django; print(django.get_version())"` | `Django-4.0.10.dist-info`, `requirements/base.txt:1` |
| Wagtail | 2.16.3 | 콘텐츠 관리 시스템 (페이지 트리 · 이미지 · 검색 · 폼 · API v2) | `bakerydemo` | `.\.venv\Scripts\python.exe -c "import wagtail; print(wagtail.__version__)"` | `wagtail-2.16.3.dist-info`, `requirements/base.txt:3` |
| Django REST framework | 3.15.1 | Wagtail API v2의 기반 | — | (직접 쓰지 않음) | `djangorestframework-3.15.1.dist-info`, `settings/base.py:62` |
| django-modelcluster / django-taggit / django-treebeard | 5.3 / 2.1.0 / 4.7.1 | 페이지 안 관계 저장 · 태그 · 페이지 트리 | — | (직접 쓰지 않음) | `*.dist-info`, `blog/models.py:7,74` |
| Pillow / Willow | 9.5.0 / 1.4.1 | 이미지 처리 · 렌디션 | — | (직접 쓰지 않음) | `Pillow-9.5.0.dist-info`, `Willow-1.4.1.dist-info` |
| wagtailfontawesome | 1.1.4 | 화면의 FontAwesome 4.7.0 CSS · 글꼴 제공 | — | (템플릿에서 `{% fontawesome_css %}`) | `wagtailfontawesome-1.1.4.dist-info`, `templates/includes/head.html:30-31`, 패키지 안 `fontawesome.css` 머리 |
| django-debug-toolbar | 3.8.1 | 개발용 디버그 도구 막대 (`/__debug__/`) | — | (서버 켜면 자동) | `django_debug_toolbar-3.8.1.dist-info`, `settings/base.py:66,78`, `urls.py:5,24` |
| django-dotenv | 1.4.1 | `manage.py`가 `.env`를 읽음 (`.env`는 현재 없음, 경고만 나옴) | `bakerydemo` | — | `manage.py:5,9`, 서버 로그의 `Not reading ….env` 경고 |
| setuptools | 81.0.0 | `wagtailfontawesome`이 `pkg_resources`를 쓰는 데 필요 (키트가 이 판으로 고정) | — | — | `setuptools-81.0.0.dist-info`, `..\setup\lock-2022.txt:3` |
| SQLite | 3.53.1 (Python 내장) | DB. 파일 `bakerydemo\bakerydemodb` (git이 무시) | `bakerydemo` | `.\.venv\Scripts\python.exe -c "import sqlite3; print(sqlite3.sqlite_version)"` | `settings/base.py:116-121`, `.gitignore`의 `bakerydemodb` |
| 검색 백엔드 | Wagtail DB 검색 (`wagtail.search.backends.database`) — Elasticsearch는 production 설정에서만 | 글 · 빵 · 매장 검색 | — | — | `settings/base.py:179-181`, `settings/production.py:54` |
| jQuery | 1.12.4 | 화면 JS (모바일 메뉴 ☰ 등) | — | — | `bakerydemo\static\js\jquery-1.12.4.min.js` 머리 |
| Bootstrap | 3.3.7 (JS · CSS) | 화면 레이아웃 · 메뉴 접기 | — | — | `static\js\bootstrap.min.js`, `static\css\bootstrap.min.css` 머리 |
| html5shiv / respond.js | 3.7.3 / 1.4.2 | 오래된 IE용 보정 (조건부 로드) | — | — | `static\js\*.min.js` 머리, `templates/includes/head.html:46-47` |
| 설치된 패키지 목록(38개) | 해당 없음 | 원본의 설치 목록 `lock-2022.txt`와 일치 | `bakerydemo` | `py -3.12 ..\setup\kituv.py pip list -p .venv` | `..\.tools\state\app.json` (`packages: 38`), `..\setup\kituv.py` 머리 |

## 2. 실행 · 검증 · 관리 명령

`manage.py`는 `DJANGO_SETTINGS_MODULE`을 기본 `bakerydemo.settings.dev`로 둔다 (`manage.py:11`). 이 PC에서는 Python 시작과 임포트가 느려서(1~2분) 명령이 오래 걸릴 수 있다.

| 도구 또는 명령 | 현재 버전 | 용도 | 실행 위치 | Windows PowerShell 명령 예시 | 확인 근거 |
|---|---|---|---|---|---|
| 개발 서버 `runserver` | 해당 없음 (Django 4.0.10에 포함) | 8040에서 원본 서버 실행. 코드가 바뀌면 StatReloader가 다시 시작 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py runserver 8040` | 교안 1부, 서버 로그 `Watching for file changes with StatReloader` |
| 시스템 점검 `check` | 해당 없음 | 설정 · 모델 점검 (DB를 바꾸지 않는다) | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py check` | Django 기본 명령 |
| 마이그레이션 목록 `showmigrations` | 해당 없음 | 적용된 · 안 된 마이그레이션 보기 (읽기만) | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py showmigrations` | Django 기본 명령 |
| 마이그레이션 `migrate` — **실행하지 않음** | 해당 없음 | DB 스키마 적용. 실제 DB를 바꾸므로 복사본에서만 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py migrate`  (복사본이면 `--database` 대신 설정 파일의 DB 경로를 바꿔 쓴다) | `Procfile:1`, `readme.md:154` |
| 마이그레이션 계획 `migrate --plan` | 해당 없음 | 적용할 순서만 보여 줌 (DB에 쓰지 않는다). 목표 판으로 올릴 때 임포트 오류를 찾는 데 쓴다 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py migrate --plan` | Django 기본 명령 (이 문서 작성 중에는 실행하지 않음) |
| 마이그레이션 생성 `makemigrations` | 해당 없음 | 모델 변경으로 마이그레이션 파일 만들기. 점검만 하려면 `--check --dry-run` | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` | Django 기본 명령 |
| 테스트 `manage.py test` | 해당 없음 | Django 테스트 러너. **현재 저장소에는 테스트가 0개** (`git ls-files`에 test 파일 없음). 4부에서 만든 뒤 쓴다 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py test` | `git ls-files \| grep -i test` 결과 없음, 교안 1부 |
| 검색 색인 `update_index` — **실행하지 않음** | 해당 없음 (Wagtail 2.16.3에 포함) | 검색 색인(`wagtailsearch_indexentry`)을 만들거나 다시 만듦. 실제 DB의 색인을 바꾸므로 복사본에서만 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py update_index` | `.venv\Lib\site-packages\wagtail\search\management\commands\update_index.py` 존재 |
| 색인 찌꺼기 정리 `search_garbage_collect` — **실행하지 않음** | 해당 없음 | 지워진 객체의 색인 정리 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py search_garbage_collect` | `…\wagtail\search\management\commands\search_garbage_collect.py` |
| 예제 데이터 적재 `load_initial_data` — **실행하지 않음** | 해당 없음 (프로젝트 명령) | 픽스처 `bakerydemo.json`과 이미지로 예제 DB를 채움. 기존 DB를 덮을 수 있다 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py load_initial_data` | `bakerydemo\base\management\commands\load_initial_data.py`, `base\fixtures\bakerydemo.json`, `readme.md:155` |
| 페이지 트리 점검 `fixtree` · `set_url_paths` — **실행하지 않음** | 해당 없음 | 페이지 트리 · URL 경로 복구 (DB를 바꾼다) | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py fixtree` | `…\wagtail\core\management\commands\` |
| 예약 발행 `publish_scheduled_pages` · `purge_revisions` · `replace_text` | 해당 없음 | 예약 발행 처리 · 오래된 리비전 삭제 · 본문 일괄 치환 (DB를 바꾼다, 실행하지 않음) | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py publish_scheduled_pages` | `…\wagtail\core\management\commands\` |
| 정적 파일 모으기 `collectstatic` | 해당 없음 | `collect_static`로 모음 (production용, `.gitignore`에 있음) | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py collectstatic --noinput` | `settings/base.py:169` `STATIC_ROOT`, `.gitignore` |
| 관리자 만들기 `createsuperuser` | 해당 없음 | 관리 화면(`/admin/`) 로그인용 계정. DB에 사용자가 생긴다 (현재 사용자 1명, 실행하지 않음) | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py createsuperuser` | Django 기본 명령, DB `auth_user` 1행 |
| 쉘 `shell` | 해당 없음 | ORM 조회 (읽기만 하면 DB를 바꾸지 않는다) | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py shell` | Django 기본 명령 |
| 데이터 내보내기 · 넣기 `dumpdata` · `loaddata` | 해당 없음 | 데이터 백업 · 복원. `loaddata`는 DB를 바꾼다 | `bakerydemo` | `.\.venv\Scripts\python.exe manage.py dumpdata --indent 2 > ..\dump.json` | Django 기본 명령 |
| DB 복사 (되돌림 기준점) | 해당 없음 | 올리기 전 DB 백업. git은 DB를 되돌리지 않는다 | `bakerydemo` | `Copy-Item bakerydemodb ..\bakerydemodb.before` | 교안 4부 「한 번에 올리기」 |
| 읽기 전용 DB 조회 (SQLite) | Python 내장 | 서버를 건드리지 않고 DB 확인 | `bakerydemo` | `.\.venv\Scripts\python.exe -c "import sqlite3; c=sqlite3.connect('file:bakerydemodb?mode=ro', uri=True); print(c.execute('select count(*) from wagtailcore_page').fetchone())"` | 이 프로젝트 조사에서 사용 |
| 포트 · 프로세스 확인 | Windows 내장 | 8040 서버가 어떤 프로세스인지 확인 | 아무 곳 | `Get-NetTCPConnection -LocalPort 8040 -State Listen` | 이 문서 작성 중 사용 |
| 서버 응답 확인 | Windows 내장 | 서버가 응답하는지 보기 (검색 · 문의 주소는 DB에 쓰므로 주의) | 아무 곳 | `(Invoke-WebRequest http://127.0.0.1:8040/ -UseBasicParsing).StatusCode` | 이 문서 작성 중 사용 |
| 패키지 목록 · 충돌 점검 (uv) | 0.13.12 | 설치 목록과 충돌 확인. 캐시를 키트 안(`.tools\uv-cache`)에 둔다 | `bakerydemo` | `py -3.12 ..\setup\kituv.py pip list -p .venv`  /  `py -3.12 ..\setup\kituv.py pip check -p .venv` | `..\setup\kituv.py` 머리 |
| 키트 점검 `check_setup.py` | 해당 없음 | 셋업 점검 (uv · Python · 앱 · 데이터 · 서버 · git · Claude Code · OS 무변경) | `modernize` | `py -3.12 setup\check_setup.py --app modernize` | `..\setup\check_setup.py` 머리, 교안 「시작 전 확인」 |
| 셋업 `bootstrap.py` | 해당 없음 | 키트 Python · `.venv` · 데이터 재구성 (`app --force`로 다시) | `modernize` | `py -3.12 setup\bootstrap.py app --force` | `..\README.md` 「Claude로 셋업」 — 실행하지 않음 (`.venv`와 DB를 다시 만든다) |
| flake8 설정 | 설치되어 있지 않음 | `setup.cfg`에 설정만 있다 (`max-line-length=120`) | — | — | `setup.cfg`, 설치 목록 38개에 flake8 없음 |
| git | 2.54.0 | 기준점 · 되돌림 (`legacy-start`) | `bakerydemo` | `git status` / `git log --oneline` / `git tag` | `git --version`, `git tag` |

## 3. 업그레이드 목표 버전 (원본 `.venv`와 분리)

목표는 Wagtail 8.1 · Django 6 · Python 3.12다 (`notes/request.md`). 아래는 **새 가상환경**에서 쓸 값이고, 원본 `.venv`의 버전은 위 표대로 그대로 둔다. 출처는 PyPI의 `wagtail 8.1` 메타데이터 · Wagtail 릴리스 노트이고 `notes/gap.md`와 같다. 이 표는 설치해 본 결과가 아니라 선언된 요구 범위다.

| 항목 | 원본 `.venv` (현재) | 목표 · 요구 범위 | 근거 |
|---|---|---|---|
| Python | 3.10.22 | 3.12 (Wagtail 8.1은 ≥3.11, Django 6.0은 ≥3.12) — 키트에 3.12.16이 이미 있음 | PyPI:wagtail 8.1, Django 6.0 릴리스 노트, `..\setup\kit.json` |
| Wagtail | 2.16.3 | 8.1 (`8.1`, `8.1.1` 등 PyPI에 있음) | PyPI:wagtail |
| Django | 4.0.10 | 6.x (Wagtail 8.1은 `Django>=5.2`, 분류에 5.2 · 6.0 · 6.1) | PyPI:wagtail 8.1 |
| django-modelcluster | 5.3 | ≥6.5, <7 | PyPI:wagtail 8.1 `requires_dist` |
| django-taggit | 2.1.0 | ≥5.0, <7 | 같은 곳 |
| django-treebeard | 4.7.1 | ≥4.8, <6 | 같은 곳 |
| djangorestframework | 3.15.1 | ≥3.18, <4 | 같은 곳 |
| Pillow | 9.5.0 | ≥9.1 (제한 없음, 3.12용 설치 파일이 있는 판으로 풀림) | 같은 곳, 교안 1부 |
| Willow | 1.4.1 | ≥1.11, <2 | 같은 곳 |
| django-debug-toolbar | 3.8.1 | 9.0.0 (Django ≥5.2, 6.0 · 6.1 지원) | PyPI:django-debug-toolbar |
| wagtailfontawesome | 1.1.4 | 대체 필요 — 최신 1.2.1(2020)도 새 판에서 로드되지 않음 (`notes/gap.md` B-3, B-4) | PyPI, `notes/problems.md` P-2 |
| modeladmin | Wagtail 내장 | 6.0에서 제거 — `wagtail-modeladmin` 외부 패키지 또는 스니펫 (`notes/problems.md` P-5) | Wagtail 6.0 릴리스 노트 |
| 검색 | Wagtail 내장 | 7.2부터 외부 라이브러리 `modelsearch`(≥1.3.2)가 처리 | Wagtail 7.2 릴리스 노트, PyPI:wagtail 8.1 |
| 새로 필요한 패키지 | — | django-permissionedforms, django-ninja, pydantic, laces, django-tasks, modelsearch, swapper | PyPI:wagtail 8.1 `requires_dist` |
| 새 가상환경 만들기 (예시, **실행하지 않음**) | — | `..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe -m venv .venv312` 같은 방식. 이름은 `.gitignore`의 `.venv*/`에 맞춘다 | `.gitignore`, 교안 4부 |
| 업그레이드용 검색 색인 | — | 올린 뒤 `update_index`가 필요한지는 복사본에서 확인 (`notes/problems.md` P-6) | `notes/gap.md` C-2 |

## 4. Claude Code 스킬 · 검증 도구 (이 bakerydemo에서 지금 쓸 수 있는 것만)

`bakerydemo`에는 프로젝트 `.claude/` 폴더가 없다. 그래서 프로젝트 스킬 · 권한 파일 · `CLAUDE.md`는 없다 (3부에서 만든다). 아래는 이 세션에서 실제로 목록에 보이는 스킬과 도구다.

| 도구 또는 명령 | 현재 버전 | 용도 | 실행 위치 | Windows PowerShell 명령 예시 | 확인 근거 |
|---|---|---|---|---|---|
| `/run` | 해당 없음 | 프로젝트 앱을 켜고 화면을 보며 변경을 확인 | Claude 창 (`bakerydemo`) | Claude 창에 `/run` | 이 세션의 스킬 목록 |
| `/code-review` | 해당 없음 | 현재 변경(diff) 또는 지정 대상의 정확성 검토 (`--fix`로 적용) | Claude 창 | Claude 창에 `/code-review medium` | 같은 목록. `ultra`는 사용자가 직접 입력해야 한다 |
| `/security-review` | 해당 없음 | 대기 중인 변경의 보안 검토 | Claude 창 | Claude 창에 `/security-review` | 같은 목록 |
| `/simplify` | 해당 없음 | 변경 코드의 재사용 · 단순화 정리 | Claude 창 | Claude 창에 `/simplify` | 같은 목록 |
| `/init` | 해당 없음 | `CLAUDE.md` 초안 만들기 (3부) | Claude 창 | Claude 창에 `/init` | 같은 목록 |
| `/update-config` · `/fewer-permission-prompts` | 해당 없음 | 권한 · 설정 파일(`settings.json`) 정리 (3부) | Claude 창 | Claude 창에 `/update-config` | 같은 목록 |
| `/loop-builder` · `/loop-evaluator` | 해당 없음 | 교육용 반복 하네스 구축 · 평가 (사용자 스킬 `~\.claude\skills\`) | Claude 창 | Claude 창에 `/loop-builder` | `~\.claude\skills\loop-builder`, `loop-evaluator` 폴더, 스킬 목록 |
| `/ralph-loop:ralph-loop` 등 | 해당 없음 | 반복 실행 플러그인 | Claude 창 | Claude 창에 `/ralph-loop:help` | 스킬 목록 (플러그인) |
| `/claude-in-chrome` | 해당 없음 | 크롬에서 화면 · 콘솔 · 네트워크 확인 (모바일 메뉴 ☰ 같은 직접 조작에 쓸 수 있음) | Claude 창 + 크롬 확장 | Claude 창에 `/claude-in-chrome` | 스킬 목록, 이 세션의 `mcp__claude-in-chrome__*` 도구 |
| 키트 선택 스킬 6개 (`upgrade-wagtail` · `tdd` · `diagnosing-bugs` · `codebase-design` · `code-review` · `grilling`) | 해당 없음 | 올리기 · 테스트 · 원인 찾기. **현재 bakerydemo에는 설치되어 있지 않다** (`.claude\skills`가 없음). 쓰려면 `..\optional-skills\install.md`로 설치 | — | — | `..\optional-skills\` 폴더, `..\optional-skills\SOURCE.md` |
| 자동 테스트 · 린트 | 없음 | 현재 저장소에 테스트도 flake8도 없다. 4부에서 만든다 | — | — | `git ls-files`, 설치 목록 |
