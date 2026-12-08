"""F1 메뉴 — 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다.

기대값은 원본 서버(8040)와 테스트 클라이언트에서 관찰한 값이다 (notes/keep.md 「메뉴」, docs/features.md).
☰ 단추를 눌러 실제로 열리고 닫히는 동작은 브라우저에서만 볼 수 있어 여기서는 마크업까지만 확인한다.
"""
import re

from tests.base import FeatureTestCase, body_of, visible_text

MENU = [
    ("Breads", "/breads/"),
    ("Locations", "/locations/"),
    ("Blog", "/blog/"),
    ("Gallery", "/gallery/"),
    ("Contact Us", "/contact-us/"),
    ("About", "/about/"),
]


class MenuTests(FeatureTestCase):
    def home(self):
        return self.client.get("/")

    # 메뉴: 홈 제목
    def test_f1_home_shows_title(self):
        response = self.home()
        self.assertEqual(response.status_code, 200)
        self.assertIn("Welcome to the Wagtail Bakery!", visible_text(body_of(response)))
        self.assertIn("<h1", body_of(response))

    # 메뉴: 위 메뉴의 항목 여섯 개와 주소
    def test_f1_top_menu_has_six_items_in_order(self):
        markup = body_of(self.home())
        nav = re.search(r'<nav[^>]*id="main-navigation".*?</nav>', markup, re.S).group(0)
        links = re.findall(r'<a[^>]*href="(/[^"]*)"[^>]*role="menuitem"[^>]*>(.*?)</a>', nav, re.S)
        found = [(re.sub(r"\s+", " ", text).strip(), href) for href, text in links]
        self.assertEqual(found, MENU)

    # 메뉴: 메뉴로 모든 화면에 간다
    def test_f1_each_menu_link_opens(self):
        for _, href in MENU:
            with self.subTest(href=href):
                self.assertEqual(self.client.get(href).status_code, 200)

    # 메뉴: 모든 화면에 같은 위 메뉴가 있다
    def test_f1_menu_is_on_every_menu_page(self):
        for _, href in MENU:
            with self.subTest(href=href):
                markup = body_of(self.client.get(href))
                self.assertIn('id="main-navigation"', markup)
                for name, link in MENU:
                    self.assertIn('href="%s"' % link, markup)

    # 메뉴: 좁은 화면의 ☰ 단추 마크업 (열고 닫는 동작은 사용자 확인 필요)
    def test_f1_mobile_toggle_markup(self):
        markup = body_of(self.home())
        self.assertIn("navbar-toggle", markup)
        self.assertIn('data-toggle="collapse"', markup)
        self.assertIn('data-target="#main-navigation"', markup)
        self.assertIn("collapse navbar-collapse", markup)

    # 메뉴: ☰ 접기가 기대는 화면 JS가 로드된다
    def test_f1_mobile_toggle_scripts_are_loaded(self):
        markup = body_of(self.home())
        self.assertIn("js/jquery-1.12.4.min.js", markup)
        self.assertIn("js/bootstrap.min.js", markup)
