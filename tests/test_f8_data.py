"""F8 데이터 — DB의 페이지와 이미지가 그대로다.

기대값은 원본 앱에서 관찰한 값이다 (notes/keep.md 「데이터」, docs/features.md의 현재 데이터 기준값).
- 수: 페이지 31(루트 포함, 모두 live) · 이미지 37 · 문서 0
- 내용: 사이트 페이지 30개를 시각을 고정하고 열어 본 화면 글자의 지문(sha256 앞 16자리)
  글자는 태그를 뺀 보이는 글자만 공백을 정리해 센다. 본문(StreamField)이 손상되면 지문이 달라진다.
"""
from tests.base import MON_10, FeatureTestCase, body_of, frozen_now, model, text_digest

# (주소, 제목, 모델, 화면 글자 지문) — 원본에서 관찰, 월요일 10시로 시각 고정
PAGES = [
    ("/", "Welcome to the Wagtail Bakery!", "base.homepage", "677ac4de087e9791"),
    ("/breads/", "Breads", "breads.breadsindexpage", "0cf6916864918393"),
    ("/breads/anadama-bread/", "Anadama", "breads.breadpage", "31761273b69bcacc"),
    ("/breads/anpan/", "Anpan", "breads.breadpage", "f03333a43183fd28"),
    ("/breads/appam-hoppers/", "Appam", "breads.breadpage", "0c7497466b0ea66f"),
    ("/breads/arepa/", "Arepa", "breads.breadpage", "3bb1203df5b4844b"),
    ("/breads/bagel/", "Bagel", "breads.breadpage", "79d1e5b8103c26c7"),
    ("/breads/baguette-french-stick-french-bread/", "Baguette", "breads.breadpage", "34a9ae8fc1584e22"),
    ("/breads/bammy/", "Bammy", "breads.breadpage", "68d6768e3093360d"),
    ("/breads/bazin/", "Bazin", "breads.breadpage", "7ccd77b939be4f6d"),
    ("/breads/bhakri/", "Bhakri", "breads.breadpage", "15cc7c9b7c11c273"),
    ("/breads/black-bread/", "Black bread", "breads.breadpage", "9b66dd622193fcda"),
    ("/breads/bolani/", "Bolani", "breads.breadpage", "409dde8d3b57e652"),
    ("/locations/", "Locations", "locations.locationsindexpage", "a38cd5a1d2776bb8"),
    ("/locations/new-york/", "Hof", "locations.locationpage", "41251edbe0dd6706"),
    ("/locations/reykjavik/", "Reykjavik", "locations.locationpage", "7410285869757d4f"),
    ("/locations/london/", "Vik", "locations.locationpage", "fbd8c387c66d3a44"),
    ("/locations/wellington/", "Selfoss", "locations.locationpage", "7c9fcf6bf8827fb7"),
    ("/locations/hofn/", "Höfn", "locations.locationpage", "0da3e62c1ab69fe1"),
    ("/locations/akranes/", "Akranes", "locations.locationpage", "2c0479521ea10b7c"),
    ("/blog/", "Blog", "blog.blogindexpage", "b77db891b396c093"),
    ("/blog/wild-yeast/", "Tracking Wild Yeast", "blog.blogpage", "eb74a5e07f2ff83f"),
    ("/blog/bread-circuses/", "Bread and Circuses", "blog.blogpage", "49172993bcf0337d"),
    ("/blog/icelandic-baking/", "The Great Icelandic Baking Show", "blog.blogpage", "2c2684b2a85f8c87"),
    ("/blog/joy-baking-soda/", "The Joy of (Baking) Soda", "blog.blogpage", "9ee0746dfa54872b"),
    ("/blog/sliced-bread/", "The Greatest Thing Since Sliced Bread", "blog.blogpage", "f0b595ffa41bf554"),
    ("/blog/desserts-benefits/", "Desserts with Benefits", "blog.blogpage", "71694e5b75158730"),
    ("/gallery/", "Gallery", "base.gallerypage", "4781da6c727c542e"),
    ("/contact-us/", "Contact Us", "base.formpage", "72a1dc0151e43645"),
    ("/about/", "About", "base.standardpage", "f0e6f542c1f7d70d"),
]

PAGE_COUNT_BY_MODEL = {
    "base.homepage": 1,
    "base.standardpage": 1,
    "base.gallerypage": 1,
    "base.formpage": 1,
    "blog.blogindexpage": 1,
    "blog.blogpage": 6,
    "breads.breadsindexpage": 1,
    "breads.breadpage": 11,
    "locations.locationsindexpage": 1,
    "locations.locationpage": 6,
}


class DataTests(FeatureTestCase):
    # 데이터: 페이지는 루트 포함 31개이고 모두 발행돼 있다
    def test_f8_page_count(self):
        pages = model("wagtailcore", "Page").objects
        self.assertEqual(pages.count(), 31)
        self.assertEqual(pages.filter(live=True).count(), 31)

    # 데이터: 이미지 37개, 문서 0개
    def test_f8_image_and_document_counts(self):
        self.assertEqual(model("wagtailimages", "Image").objects.count(), 37)
        self.assertEqual(model("wagtaildocs", "Document").objects.count(), 0)

    # 데이터: 페이지 종류별 개수
    def test_f8_page_count_by_kind(self):
        counts = {}
        for page in model("wagtailcore", "Page").objects.exclude(depth=1):
            key = "%s.%s" % (page.content_type.app_label, page.content_type.model)
            counts[key] = counts.get(key, 0) + 1
        self.assertEqual(counts, PAGE_COUNT_BY_MODEL)

    # 데이터: 사이트 설정(주소 127.0.0.1:8000, 루트 페이지 60)
    def test_f8_site_record(self):
        site = model("wagtailcore", "Site").objects.get()
        self.assertEqual((site.hostname, site.port, site.root_page_id), ("127.0.0.1", 8000, 60))

    # 데이터: 예제 데이터의 부속 기록 수 (저자 · 푸터 · 재료 · 영업시간 · 태그)
    def test_f8_related_record_counts(self):
        self.assertEqual(model("base", "People").objects.count(), 4)
        self.assertEqual(model("base", "FooterText").objects.count(), 1)
        self.assertEqual(model("breads", "BreadIngredient").objects.count(), 5)
        self.assertEqual(model("locations", "LocationOperatingHours").objects.count(), 42)
        self.assertEqual(model("taggit", "Tag").objects.count(), 13)

    # 데이터: 사이트 페이지 30개의 제목과 화면 글자가 원본 그대로다
    def test_f8_every_page_text_is_unchanged(self):
        with frozen_now(MON_10):
            for path, title, kind, digest in PAGES:
                with self.subTest(path=path):
                    response = self.client.get(path)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.context["page"].title, title)
                    page = response.context["page"]
                    self.assertEqual(
                        "%s.%s" % (page.content_type.app_label, page.content_type.model), kind
                    )
                    self.assertEqual(text_digest(body_of(response)), digest)
