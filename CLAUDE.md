# bakerydemo 현대화 — Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12

2022-04-11에 멈춘 Wagtail 공식 예제 빵집 사이트(bakerydemo `64a1021`)를 현행 판으로 올린다. 올린 뒤에도 유저가 쓰는 기능은 지금과 그대로여야 한다. 답과 보고는 한국어로 쓴다.

| | 원본(지금) | 목표 |
|---|---|---|
| Python | 3.10.22 (`.venv`) | 3.12 |
| Django | 4.0.10 | 6.x |
| Wagtail | 2.16.3 | 8.1 |

- 한 번에 목표 판으로 올린다. 새 가상환경에 목표 판을 설치하고, 테스트가 모두 통과할 때까지 고친다. 실패가 많아 원인을 가릴 수 없을 때만 기준점으로 돌아가 판을 나눠 올린다(순서는 Wagtail 문서의 지원 표로 정한다). 그 판단은 사람이 한다.
- 이 저장소의 범위는 유저가 쓰는 화면과 외부 연동 API(`/api/v2/pages/`)다. 관리 화면(`/admin/`)은 범위 밖이지만, 서버가 뜨는 데 걸리는 부분(`modeladmin` 앱 등록 등)은 다룬다.

## 먼저 읽을 것

| 문서 | 내용 |
|---|---|
| `notes/request.md` | 요청: 목표 판과 유지할 기능 여덟 가지 |
| `notes/keep.md` | 기능마다 "행동 → 결과"와 실측 수치. 4절에 정정이 있다 |
| `docs/features.md` | 현재 서버 기능 일람 (확인 상태 포함) |
| `notes/gap.md` | 올리기를 막는 것 · 깨질 수 있는 것 (근거와 확정/추측) |
| `notes/problems.md` | 풀 문제 P-1~P-9와 풀지 않는 항목 |
| `harness/CONTRACT.md` | 검증 기준: 목표 · 유지할 기능과 검사 · 완료 기준 · 변경 범위 |
| `docs/tools.md` | 도구와 명령 일람 |

## 기능 보존 원칙

- 「기능이 그대로」의 기준은 **원본 앱이 실제로 내는 결과**다. 업무 규칙을 새로 계산하지 않는다. 기대값은 `notes/keep.md` · `docs/features.md` · `notes/baseline/`에 적힌 관찰값과, 원본 `.venv`로 직접 돌려 본 결과에서 가져온다.
- 새 판이 원본의 버그를 고쳐서 결과가 달라지면 임의로 맞추지 않는다. 원본 동작을 재현할지, 기대값을 바꿀지는 사람이 정하고 `notes/decisions.md`에 까닭과 함께 한 줄 적는다.
- 지킬 기능 여덟 가지: 메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · 외부 연동 API · DB 데이터(페이지 31 · 이미지 37). 줄마다 어떤 검사로 지키는지는 `harness/CONTRACT.md`에 있다.
- 올린 뒤에도 같아야 하는 값의 예: 블로그 글 순서와 태그별 글 수, 빵 11개의 원산지 · 종류, 매장 slug와 제목의 어긋남(`london`=Vik), `q=bread` 결과 6개, API `total_count`(pages 30 · images 37 · documents 0), API 응답의 항목 이름.

## 폴더와 Claude의 권한

| 폴더 · 파일 | 역할 | Claude 권한 |
|---|---|---|
| `bakerydemo/` (앱 코드 · 템플릿 · 설정 · 마이그레이션) | 올릴 대상 | 한 번에 올리는 단계에서 계획을 받은 뒤 고친다. 고칠 때마다 확인 창이 뜬다 |
| `bakerydemo/base/fixtures/` · `bakerydemo/media/` | 예제 데이터 · 이미지 원본 | 고치지 않는다 |
| `requirements/` | 의존성 목록 | 고치기 전에 묻는다 |
| `tests/` | 기능 중심 테스트(4부에서 만든다) | 테스트 스킬이 만들 때만 쓴다. 기준점 뒤에는 고치지 않는다 |
| `tests/expected/` | 기대값(원본에서 관찰한 결과) | 고치지 않는다 (권한으로 막아 두었다) |
| `notes/` · `docs/` | 기록 | 묻지 않고 쓴다 |
| `notes/baseline/` | 원본 API 응답 저장본 | 고치지 않는다 (권한으로 막아 두었다) |
| `harness/` | 검증 기준 `CONTRACT.md` | 기준점 뒤에는 「문제 기록」 절만 고친다 |
| `.claude/` · `CLAUDE.md` | 스킬 · 권한 · 규칙 | 고칠 때마다 사람이 확인한다 |
| `.venv/` | **원본 가상환경** | 읽기와 실행만. 설치 · 삭제 · 수정은 하지 않는다 |
| `bakerydemodb`(저장소 맨 위) | 원본 DB (git이 무시) | 실제 DB에는 쓰는 명령을 하지 않는다. 복사본이나 테스트 DB에서만 한다 |

## 실행 환경 (Windows PowerShell, `bakerydemo` 폴더에서)

가상환경을 활성화하지 않고 앱 Python을 경로로 부른다. 이 PC는 Python 시작과 임포트가 느려서 명령이 1~2분 걸릴 수 있다.

| 하는 일 | 명령 |
|---|---|
| 원본 Python 판 | `.\.venv\Scripts\python.exe --version` |
| 원본 서버(8040) | `.\.venv\Scripts\python.exe manage.py runserver 8040` — 켜기 전에 묻는다. 8040은 이미 응답 중일 수 있다 |
| Django 점검 | `.\.venv\Scripts\python.exe manage.py check` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` (테스트는 별도 테스트 DB를 쓴다) |
| 마이그레이션 상태 · 계획(읽기만) | `.\.venv\Scripts\python.exe manage.py showmigrations` · `manage.py migrate --plan` |
| 모델 변경 점검(파일을 만들지 않음) | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| git 조회 | `git status` · `git diff` · `git log` · `git show` · `git tag --list` |
| 설치된 패키지 확인 | `py -3.12 ..\setup\kituv.py pip list -p .venv` |
| 새 가상환경(목표 판) | 이름 `.venv312` (git이 무시한다: `.gitignore`의 `.venv*/`). 만들기 · 설치는 묻고 한다. Python 3.12는 `..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe` |

- 새 가상환경을 만든 뒤의 명령은 `.\.venv312\Scripts\python.exe`로 바꿔 쓴다.
- 명령은 한 줄에 하나씩 실행한다. `;` · `&&`로 이어 붙이거나 앞에 `cd`를 붙이면 권한 규칙과 맞지 않아 확인 창이 뜬다. 셸은 이미 `bakerydemo` 폴더에 있다.
- 서버 응답을 볼 때, `/search/?q=…`와 문의 폼 POST는 DB에 기록을 남긴다. 실제 서버(8040)로 보내지 않고 테스트 DB에서 확인한다.

## 공통 규칙

1. **테스트와 기대값은 고치지 않는다.** 테스트가 실패하면 테스트나 기대값을 바꿔 통과시키지 말고 앱 코드의 원인부터 찾는다. 바꾸는 것이 옳아 보여도 먼저 사람에게 묻는다.
2. **원본 `.venv`는 건드리지 않는다.** 올리기는 새 가상환경에서 한다. `.venv`에는 `pip install` · `uninstall` · 삭제를 하지 않는다.
3. **실제 DB는 복사본으로 지킨다.** 올리기 전에 `Copy-Item bakerydemodb ..\bakerydemodb.before`로 저장소 밖에 복사해 둔다(사람이 한다). `migrate` · `update_index` · `load_initial_data` · `loaddata` · `flush`는 실제 DB에 하지 않는다. 시험은 복사본이나 테스트 DB에서 한다. git은 DB와 가상환경을 되돌리지 않는다.
4. **한 번에 한 문제만 고친다.** `notes/problems.md`의 문제 하나씩, 승인된 바꿀 파일만 고친다. 그 밖은 읽기만 한다.
5. **원인을 먼저 찾는다.** 분석 단계에서는 코드를 고치지 않고, 근거(파일:줄)와 함께 바꿀 파일 · 건드리지 않을 파일 · 영향 기능을 정한다.
6. **일반적인 코드로 고친다.** 테스트 데이터의 값에 맞춘 분기나 상수를 넣지 않는다(테스트를 속이는 것이다).
7. **커밋 · 태그 · 푸시는 사람이 한다.** 요청받지 않으면 `git commit` · `git tag` · `git push`를 하지 않는다. `git add`도 묻는다.
8. 확인하지 못한 것은 「추측」이라고 쓴다. 지식으로 판 번호나 API를 단정하지 말고, 공식 릴리스 노트나 설치된 패키지의 소스로 확인한다.
9. 판단한 것(원본과 달라지는 결과를 받아들이는 것 등)은 `notes/decisions.md`에 까닭과 함께 한 줄씩 적는다. 사람이 정한 것만 적는다.

## 보고 틀

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 읽을 곳: 이번에 바꾼 기록 · 파일과 그 안의 절
4. 사람이 판단할 것: 1~3줄. 마음에 들지 않을 때 다시 요청하는 말 한 줄

- 테스트 결과는 명령 출력의 요약 줄을 그대로 옮긴다(예: `Ran 24 tests … OK`).
- 직접 확인하지 못한 것은 「추측」, 직접 조작이 필요한 것은 「사용자 확인 필요」라고 쓴다.

## 이름 규칙

- 테스트: `tests/test_<F번호>_<이름>.py`, 테스트 함수는 `test_f<번호>_…`로 시작한다. `F번호`는 `harness/CONTRACT.md` 「유지할 기능」 표의 번호다. 테스트 바로 위 주석에 그 기능 이름을 표의 말 그대로 적는다.
- 기대값: `tests/expected/`. 원본 API 응답: `notes/baseline/`.
- 메모: `notes/analysis-<문제ID>.md`(원인 분석, 예 `notes/analysis-P-6.md`) · `notes/review-<문제ID>.md`(코드 리뷰) · `notes/decisions.md`(판단 기록).
- ★ = 이번 수정의 영향을 받아 깨지기 쉬운 기능이다(`notes/problems.md`와 `notes/gap.md`의 위험이 걸린 기능).

## 스킬 (`.claude/skills/`)

| 스킬 | 하는 일 |
|---|---|
| `analyze-cause` | 문제 하나의 원인 · 바꿀 범위 · 영향 기능을 코드로 찾아 기록한다(코드는 고치지 않는다) |
| `feature-tests` | 원본에서 관찰한 결과를 기대값으로 기능 중심 테스트를 만든다 |
| `fix-issue` | 승인한 바꿀 파일만 고치고 테스트로 확인한 뒤 `review-diff`를 받는다 |
| `review-diff` | 이 대화를 모르는 눈으로 diff와 검사 출력을 리뷰한다 |

스킬은 문제 번호 · 파일 이름을 적지 않고, 부를 때 붙인 입력(`$ARGUMENTS`)을 자료로 읽는다. 이 파일의 규칙은 스킬이 다시 옮겨 적지 않고 가리킨다.

## 이 규칙이 지키지 못하는 것

이 파일과 `.claude/settings.json`은 Claude가 따르는 규칙과 권한이다. 아래는 규칙만으로 막지 못한다. 사람이 git과 명령 출력으로 확인한다.

- 권한의 `deny`는 파일 편집 도구와 명령 접두어에 걸린다. 셸 우회(리다이렉트, `python -c`로 파일 쓰기, 접두어가 다른 명령)나 규칙에 적히지 않은 변형까지 모두 막지는 못한다.
- `.venv`는 git이 무시해서 변경을 git으로 알 수 없다. 확인 방법: `py -3.12 ..\setup\kituv.py pip list -p .venv`가 `..\setup\lock-2022.txt`의 38개와 같은지 본다.
- `bakerydemodb`도 git이 무시한다. 올리기 전에 사람이 만든 복사본(`..\bakerydemodb.before`)과 페이지 · 이미지 수를 견줘 본다.
- 테스트 · 기대값을 고쳤는지는 기준점 태그부터의 `git diff <기준점 태그> --stat -- tests`로 확인한다.
