"""F10 머리의 검색창 — 모든 화면 머리의 검색 폼 (docs/features.md, notes/keep.md에는 없는 기능)."""
import re

from tests.base import FeatureTestCase, body_of


class HeaderSearchTests(FeatureTestCase):
    # 머리 검색창: 모든 화면의 머리에 /search로 GET을 보내는 폼이 있다
    def test_f10_header_has_search_form(self):
        for path in ("/", "/blog/", "/contact-us/"):
            with self.subTest(path=path):
                markup = body_of(self.client.get(path))
                self.assertTrue(re.search(r'<form action="/search" method="get" class="search"', markup))
                self.assertIn('name="q"', markup)

    # 머리 검색창: /search?q=bread는 /search/?q=bread로 영구 이동한다 (이동만 확인하고 따라가지 않는다)
    def test_f10_search_without_slash_redirects(self):
        response = self.client.get("/search", {"q": "bread"})
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response["Location"], "/search/?q=bread")
