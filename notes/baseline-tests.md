# 4부: 원본 기능 테스트 기준점

원본 `.venv`(Python 3.10 · Django 4.0.10 · Wagtail 2.16.3)에서 기능 테스트를 돌린 결과와, 이 기준점 뒤로 고정하는 값이다.

## 결과 (고정값)

- 명령: `.\.venv\Scripts\python.exe manage.py test` (별도 테스트 DB, 실제 DB는 쓰지 않는다)
- 출력: `Found 65 test(s)` · `Ran 65 tests in 314.229s` · `OK`
- 기능별 개수: F1 메뉴 6 · F2 블로그 8 · F3 빵 4 · F4 매장 8 · F5 검색 11 · F6 문의 6 · F7 API 8 · F8 데이터 6 · F9 공통 화면 6 · F10 머리 검색창 2

## 기대값의 위치 (CLAUDE.md · harness/CONTRACT.md의 `tests/expected/` 서술을 바로잡는다)

`tests/expected/`는 권한으로 쓰기가 막혀 있어 쓰지 못했다. 대신 아래에 둔다. 기준점 뒤에는 고치지 않는다.

- 각 `tests/test_f*.py` 안의 값: 원본 앱에서 관찰한 값(순서, 개수, 원산지, 영업시간, 화면 글자 지문 등)
- `notes/baseline/api-*.json` 5개: 원본 API 응답 원문 (F7이 읽는다)

## 변이 검사 (임시 복사본에서 동작 하나씩 바꿔 해당 테스트가 실패하는지 확인)

15건 모두 해당 테스트가 실패했다. 저장소 원본은 바꾸지 않았다.

| 변이 | 실패한 테스트 |
|---|---|
| M01 블로그 정렬 뒤집기 | test_f2_post_list_order 외 |
| M02 태그 걸러내기 제거 | test_f2_yeast_tag_keeps_only_its_posts 외 |
| M03 빵 원산지 칸에 종류 표시 | test_f3_each_bread_shows_origin_and_type 외 |
| M04 빵 목록 정렬 뒤집기 | test_f3_list_has_eleven_breads_newest_first 외 |
| M05 영업 상태 조건 뒤집기 | test_f4_monday_morning_all_open 외 |
| M06 Closed 문구 변경 | test_f4_vik_hours_and_address 외 |
| M07 검색에서 매장 제외 | test_f5_location_is_found |
| M08 검색 기록 제거 | test_f5_search_records_the_query |
| M09 감사 문구 제거 | test_f6_valid_submission_shows_thank_you |
| M10 이미지 API 등록 제거 | test_f7_images_list_matches_original |
| M11 ☰ 단추 대상 변경 | test_f1_mobile_toggle_markup |
| M12 문단 블록 글자 변경 | test_f8_every_page_text_is_unchanged |
| M13 재료 한 개 누락 | test_f8_related_record_counts |
| M14 갤러리가 모든 이미지를 보임 | test_f9_gallery_shows_eleven_pictures |
| M15 머리 검색창 주소 변경 | test_f10_header_has_search_form |

- M08의 첫 변이(`add_hit()`만 제거)는 테스트를 통과했다. 검색어 행은 `Query.get`이 만들고 `add_hit`은 횟수만 올리는데, 테스트는 행의 존재만 보기 때문이다. 변이를 `Query.get` 제거로 바꾸자 실패했다. 조회 횟수(hits)는 테스트가 확인하지 않는다.

## 자동 검사하지 않는 것

- 개발 전용 주소 `/favicon.ico` · `/test404/` · `/test500/`: 테스트 실행기가 DEBUG를 꺼서 등록되지 않는다.
- 메일은 테스트 메일함(locmem)으로 확인했고 실제 발송은 확인하지 않았다.
