"""F4 매장 — 영업시간과 영업 상태 문구가 보인다.

기대값은 원본 앱에서 관찰한 값이다 (notes/keep.md 「매장」 + 4절 정정, docs/features.md).
영업 상태는 서버 시각으로 정해지므로 시각을 고정해 확인한다 (2026-12-07 월 / 12-11 금 / 12-06 일).
"""
from tests.base import (
    FRI_10, MON_03, MON_10, SUN_23, FeatureTestCase, body_of, frozen_now, hrefs, visible_text,
)

LIST_ORDER = [
    "/locations/akranes/",
    "/locations/new-york/",
    "/locations/hofn/",
    "/locations/reykjavik/",
    "/locations/wellington/",
    "/locations/london/",
]
# 주소(slug)와 제목이 어긋난 채로 들어 있는 원본 데이터
TITLE_BY_SLUG = {
    "akranes": "Akranes",
    "new-york": "Hof",
    "hofn": "Höfn",
    "reykjavik": "Reykjavik",
    "wellington": "Selfoss",
    "london": "Vik",
}
OPEN = "This location is currently open"
CLOSED = "Sorry, this location is currently closed"
VIK_HOURS = (
    "MON : 6 a.m. - 8 p.m. TUES : 5 a.m. - 9 p.m. WED : 8 a.m. - 6 p.m. THUR : 7 a.m. - 7 p.m. "
    "FRI : Closed SAT : 7 a.m. - 7 p.m. SUN : 9 a.m. - noon"
)
REYKJAVIK_HOURS = (
    "MON : 9 a.m. - 6 p.m. TUES : 9 a.m. - 8 p.m. WED : 6 a.m. - 6 p.m. THUR : 9 a.m. - 10 p.m. "
    "FRI : 9 a.m. - 6 p.m. SAT : 9 a.m. - 1 p.m. SUN : Closed"
)


def status_by_slug(client):
    result = {}
    for slug in TITLE_BY_SLUG:
        text = visible_text(body_of(client.get("/locations/%s/" % slug)))
        result[slug] = "open" if OPEN in text else "closed" if CLOSED in text else "unknown"
    return result


class LocationTests(FeatureTestCase):
    # 매장: 목록에 매장 6곳이 제목순으로 나온다
    def test_f4_list_has_six_locations_by_title(self):
        response = self.client.get("/locations/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(hrefs(body_of(response), r"/locations/[^\"/]+/"), LIST_ORDER)

    # 매장: 주소(slug)와 제목이 원본 그대로 어긋나 있다
    def test_f4_slug_and_title_pairs_are_kept(self):
        for slug, title in TITLE_BY_SLUG.items():
            with self.subTest(slug=slug):
                response = self.client.get("/locations/%s/" % slug)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["page"].title, title)

    # 매장: Vik의 영업시간과 주소 (금요일은 Closed)
    def test_f4_vik_hours_and_address(self):
        with frozen_now(MON_10):
            text = visible_text(body_of(self.client.get("/locations/london/")))
        self.assertIn("Opening hours " + VIK_HOURS, text)
        self.assertIn("Klettsvegi 1, 870 Vík, Iceland", text)

    # 매장: Reykjavik의 영업시간과 주소 (일요일은 Closed)
    def test_f4_reykjavik_hours_and_address(self):
        with frozen_now(MON_10):
            text = visible_text(body_of(self.client.get("/locations/reykjavik/")))
        self.assertIn("Opening hours " + REYKJAVIK_HOURS, text)
        self.assertIn("Laugavegur 36, 101 Reykjavík, Iceland", text)

    # 매장: 월요일 10시에는 모든 매장이 영업 중이라고 보인다
    def test_f4_monday_morning_all_open(self):
        with frozen_now(MON_10):
            self.assertEqual(set(status_by_slug(self.client).values()), {"open"})

    # 매장: 월요일 새벽 3시에는 모든 매장이 영업 중이 아니라고 보인다
    def test_f4_monday_night_all_closed(self):
        with frozen_now(MON_03):
            self.assertEqual(set(status_by_slug(self.client).values()), {"closed"})

    # 매장: 금요일 10시에는 Vik만 쉬고 나머지는 영업 중이다
    def test_f4_friday_only_vik_is_closed(self):
        with frozen_now(FRI_10):
            status = status_by_slug(self.client)
        self.assertEqual(status["london"], "closed")
        self.assertEqual({v for k, v in status.items() if k != "london"}, {"open"})

    # 매장: 일요일 밤 11시에는 모든 매장이 영업 중이 아니라고 보인다
    def test_f4_sunday_night_all_closed(self):
        with frozen_now(SUN_23):
            self.assertEqual(set(status_by_slug(self.client).values()), {"closed"})
