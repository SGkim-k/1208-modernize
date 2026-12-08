"""F3 빵 — 빵마다 원산지와 종류가 보인다.

기대값은 원본 앱에서 관찰한 값이다 (notes/keep.md 「빵」 + 4절 정정, docs/features.md).
빵 목록의 순서는 알파벳순이 아니라 발행일 내림차순이다.
"""
import re

from tests.base import FeatureTestCase, body_of, hrefs, visible_text

BREADS_IN_LIST_ORDER = [
    "/breads/bolani/",
    "/breads/black-bread/",
    "/breads/bhakri/",
    "/breads/bazin/",
    "/breads/bammy/",
    "/breads/baguette-french-stick-french-bread/",
    "/breads/bagel/",
    "/breads/arepa/",
    "/breads/appam-hoppers/",
    "/breads/anpan/",
    "/breads/anadama-bread/",
]

# slug: (원산지, 종류) — 원산지가 여러 개면 화면에 공백으로 이어져 보인다
ORIGIN_AND_TYPE = {
    "anadama-bread": ("United States (New England)", "Yeast bread"),
    "anpan": ("Japan", "Sweet bun"),
    "appam-hoppers": ("India (Kerala) Sri Lanka", "Varies widely"),
    "arepa": ("South America (Northern)", "Cornbread"),
    "bagel": ("Polish/Ashkenazi Jewish", "Yeast bread"),
    "baguette-french-stick-french-bread": ("France", "Yeast bread"),
    "bammy": ("Jamaica", "Flatbread"),
    "bazin": ("Libya", "Unleavened bread"),
    "bhakri": ("India Pakistan", "Unleavened Flatbread"),
    "black-bread": ("Scandinavia", "Rye bread"),
    "bolani": ("Afghanistan", "Flatbread"),
}


class BreadTests(FeatureTestCase):
    # 빵: 목록에 빵 11개가 발행일 내림차순으로 나온다
    def test_f3_list_has_eleven_breads_newest_first(self):
        response = self.client.get("/breads/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(hrefs(body_of(response), r"/breads/[^\"/]+/"), BREADS_IN_LIST_ORDER)

    # 빵: 11개는 한 쪽에 다 나오고, 없는 쪽 번호는 보정된다
    def test_f3_list_pagination_is_corrected_not_an_error(self):
        for page in ("2", "abc"):
            with self.subTest(page=page):
                response = self.client.get("/breads/", {"page": page})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(hrefs(body_of(response), r"/breads/[^\"/]+/"), BREADS_IN_LIST_ORDER)

    # 빵: 빵마다 원산지와 종류가 보인다
    def test_f3_each_bread_shows_origin_and_type(self):
        for slug, expected in ORIGIN_AND_TYPE.items():
            with self.subTest(slug=slug):
                response = self.client.get("/breads/%s/" % slug)
                self.assertEqual(response.status_code, 200)
                found = re.search(r"Origin (.*?) Type (.*?) Copyright", visible_text(body_of(response)))
                self.assertIsNotNone(found)
                self.assertEqual(found.groups(), expected)

    # 빵: 원산지가 여럿인 빵은 모두 보인다
    def test_f3_bread_with_two_origins_shows_both(self):
        text = visible_text(body_of(self.client.get("/breads/appam-hoppers/")))
        self.assertIn("India (Kerala)", text)
        self.assertIn("Sri Lanka", text)
