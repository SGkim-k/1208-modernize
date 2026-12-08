"""F9 공통 화면 — 갤러리 · About · 사이트맵 · 없는 주소 (docs/features.md, notes/keep.md에는 없는 기능).

개발 전용 주소(/favicon.ico · /test404/ · /test500/)는 개발 설정(DEBUG=True)에서만 등록되고,
테스트 실행기는 DEBUG를 끄므로 여기서 확인하지 않는다 (docs/features.md의 [코드]).
"""
import re

from tests.base import FeatureTestCase, body_of, visible_text

SITEMAP_PATHS = (
    ["/", "/breads/"]
    + [
        "/breads/anadama-bread/", "/breads/anpan/", "/breads/appam-hoppers/", "/breads/arepa/",
        "/breads/bagel/", "/breads/baguette-french-stick-french-bread/", "/breads/bammy/",
        "/breads/bazin/", "/breads/bhakri/", "/breads/black-bread/", "/breads/bolani/",
    ]
    + [
        "/locations/", "/locations/new-york/", "/locations/reykjavik/", "/locations/london/",
        "/locations/wellington/", "/locations/hofn/", "/locations/akranes/",
    ]
    + [
        "/blog/", "/blog/wild-yeast/", "/blog/bread-circuses/", "/blog/icelandic-baking/",
        "/blog/joy-baking-soda/", "/blog/sliced-bread/", "/blog/desserts-benefits/",
    ]
    + ["/gallery/", "/contact-us/", "/about/"]
)
GALLERY_CAPTIONS = (
    "Breads 1 Breads 2 Breads 3 Breads 4 Breads 5 Breads 6 Yeast Bedouins Ølandshvedebrød Soda Bread Sandwich Bread"
)


class CommonScreenTests(FeatureTestCase):
    # 공통 화면: 갤러리에 사진 11장이 보인다
    def test_f9_gallery_shows_eleven_pictures(self):
        response = self.client.get("/gallery/")
        self.assertEqual(response.status_code, 200)
        markup = body_of(response)
        self.assertEqual(len(re.findall(r'class="gallery-figure"', markup)), 11)
        self.assertIn(GALLERY_CAPTIONS, visible_text(markup))

    # 공통 화면: About 화면
    def test_f9_about_page(self):
        response = self.client.get("/about/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Demo Site!", visible_text(body_of(response)))

    # 공통 화면: 사이트맵에 페이지 30개가 있고 주소는 DB의 사이트 설정을 따른다
    def test_f9_sitemap_lists_thirty_pages(self):
        response = self.client.get("/sitemap.xml")
        self.assertEqual(response.status_code, 200)
        locs = re.findall(r"<loc>(.*?)</loc>", body_of(response))
        self.assertEqual(locs, ["http://127.0.0.1:8000" + path for path in SITEMAP_PATHS])

    # 공통 화면: 없는 주소는 404다
    def test_f9_unknown_path_is_404(self):
        self.assertEqual(self.client.get("/no-such-page/").status_code, 404)

    # 공통 화면: 올려 둔 문서가 없어 /documents/는 404다
    def test_f9_documents_root_is_404(self):
        self.assertEqual(self.client.get("/documents/").status_code, 404)

    # 공통 화면: 푸터 문구는 스니펫에서 온다
    def test_f9_footer_text(self):
        text = visible_text(body_of(self.client.get("/")))
        self.assertIn('Copyright The Wagtail Bakery , 2019. All rights reserved.', text)
        self.assertIn("If you read a lot you're well read / If you eat a lot you're well bread.", text)
