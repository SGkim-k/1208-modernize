# 업그레이드 시험 설치 결과 (코드는 고치지 않음)

2026-12-08. `.venv312`에 목표 판을 설치하고, 앱 코드를 그대로 둔 채 어디서 막히는지만 확인했다.

## 설치

- 명령: `py -3.12 ..\setup\kituv.py pip install "wagtail>=8.1,<8.2" "Django>=6.0,<6.1" wagtail-modeladmin django-dotenv django-debug-toolbar -p .venv312`
- 첫 시도는 압축 해제 중 `액세스가 거부되었습니다 (os error 5)`로 실패했다(`.tools\uv-cache`, 추측: 백신 검사). 같은 명령을 다시 하자 성공했다.
- 결과: Django 6.0.11 · Wagtail 8.1 · wagtail-modeladmin 2.5.0, 의존성 해석 42개. 즉 Wagtail 8.1과 Django 6.0 조합은 풀린다.
- `requirements/`는 고치지 않았다. 아직 설치 시험용 목록일 뿐이다.

## `manage.py check` (`.venv312`)

첫 단계에서 멈춘다: `ModuleNotFoundError: No module named 'wagtail.contrib.modeladmin'` (`bakerydemo/settings/base.py:57`).
앱을 불러오는 단계에서 멈추므로 아래 항목은 이것을 고친 뒤에야 순서대로 드러난다.

## 코드 검색으로 찾은 고칠 곳 (추적 파일 기준)

| 항목 | 위치 | 고치는 방향 |
|---|---|---|
| `wagtail.contrib.modeladmin` | `settings/base.py:57`, `base/wagtail_hooks.py:1` | `wagtail-modeladmin` 패키지의 앱 이름으로 교체 |
| `wagtail.core.*` 임포트 | `base/blocks.py`, `base/models.py`, `base/templatetags/navigation_tags.py`, `blog/models.py`, `breads/models.py`, `locations/models.py`, `search/views.py`, `urls.py`, `settings/base.py`, `load_initial_data.py` | `wagtail.*`로 변경 |
| `wagtail.core` 마이그레이션 임포트 | `*/migrations/*.py` 8개 | 임포트 경로 변경 (마이그레이션 고치기는 별도 판단) |
| `wagtail.admin.edit_handlers`, `*ChooserPanel`, `StreamFieldPanel` | `base/models.py`, `blog/models.py`, `breads/models.py`, `locations/models.py` | `wagtail.admin.panels`의 `FieldPanel`로 통일 |
| `locations/models.py:10` 임포트 | `StreamField`를 edit_handlers에서 가져옴 | `wagtail.fields.StreamField`로 |
| `wagtail.search.models.Query` | `search/views.py:6` | `wagtail.contrib.search_promotions.models` 쪽으로 이동 여부 확인 후 변경 (테스트는 두 위치를 다 시도한다) |
| `wagtailfontawesome` | `templates/includes/head.html`, `requirements/base.txt` | 새 판과 호환되지 않아 정적 CSS 등으로 대체 |

## 확인하지 못한 것

- 위 항목을 고친 뒤 이어서 나오는 오류. 이 파일은 1회 시험 결과다.
- 테스트 65개 실행 (코드를 고치기 전이라 실행하지 않았다).
- `StreamField` 열 TEXT → JSON 전환 등 DB 쪽 영향 (`notes/gap.md`의 추측 항목).
