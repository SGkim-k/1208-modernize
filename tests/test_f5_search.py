"""F5 검색 — 검색하면 맞는 글 · 빵 · 매장이 나온다.

기대값은 원본 앱에서 관찰한 값이다 (notes/keep.md 「검색」 + 4절 정정, docs/features.md).
검색은 DB에 검색어 기록을 남기므로 테스트 DB에서만 확인한다.
"""
from tests.base import FeatureTestCase, body_of, hrefs, query_model, visible_text

BREAD_RESULTS = [
    "/breads/bagel/",
    "/breads/black-bread/",
    "/blog/bread-circuses/",
    "/blog/icelandic-baking/",
    "/blog/joy-baking-soda/",
    "/blog/sliced-bread/",
]
NOTHING_SEARCHED = "You didn’t search for anything!"
NO_RESULTS = "No results found"


def result_links(markup):
    return hrefs(markup, r"/(?:blog|breads|locations)/[^\"]+")


class SearchTests(FeatureTestCase):
    index_search = True

    def search(self, query, **extra):
        params = {"q": query}
        params.update(extra)
        return self.client.get("/search/", params)

    # 검색: bread를 검색하면 글 · 빵 여섯 개가 나온다
    def test_f5_bread_finds_six_results(self):
        response = self.search("bread")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result_links(body_of(response)), BREAD_RESULTS)

    # 검색: 결과 앞에 종류 라벨이 붙는다
    def test_f5_results_are_labelled_by_kind(self):
        text = visible_text(body_of(self.search("bread")))
        self.assertIn("Blog post: Bread and Circuses", text)
        self.assertIn("Bread Bagel", text)
        self.assertIn("Bread Black bread", text)

    # 검색: 대소문자를 가리지 않는다
    def test_f5_search_ignores_case(self):
        self.assertEqual(result_links(body_of(self.search("BREAD"))), BREAD_RESULTS)

    # 검색: 매장이 검색된다
    def test_f5_location_is_found(self):
        markup = body_of(self.search("reykjavik"))
        self.assertEqual(result_links(markup), ["/locations/reykjavik/"])
        self.assertIn("Location: Reykjavik", visible_text(markup))

    # 검색: 글이 검색된다
    def test_f5_blog_post_is_found(self):
        self.assertEqual(result_links(body_of(self.search("yeast"))), ["/blog/wild-yeast/"])

    # 검색: 짧은 검색어로 여러 글이 나온다
    def test_f5_single_letter_query_finds_five_posts(self):
        self.assertEqual(
            result_links(body_of(self.search("a"))),
            [
                "/blog/wild-yeast/",
                "/blog/bread-circuses/",
                "/blog/icelandic-baking/",
                "/blog/sliced-bread/",
                "/blog/desserts-benefits/",
            ],
        )

    # 검색: london은 매장 주소(slug)에만 있어서 결과가 없다
    def test_f5_london_has_no_results(self):
        markup = body_of(self.search("london"))
        self.assertEqual(result_links(markup), [])
        self.assertIn(NO_RESULTS, markup)

    # 검색: 맞는 것이 없으면 결과 없음 안내가 나온다
    def test_f5_no_match_shows_notice(self):
        markup = body_of(self.search("zzzz"))
        self.assertEqual(result_links(markup), [])
        self.assertIn(NO_RESULTS, markup)

    # 검색: 검색어 없이 열면 안내 문구가 나온다
    def test_f5_empty_query_shows_prompt(self):
        for response in (self.client.get("/search/"), self.search("")):
            with self.subTest():
                self.assertEqual(response.status_code, 200)
                text = visible_text(body_of(response))
                self.assertIn(NOTHING_SEARCHED, text)
                self.assertNotIn(NO_RESULTS, text)

    # 검색: 없는 쪽 번호도 오류가 아니다
    def test_f5_page_beyond_last_is_not_an_error(self):
        response = self.search("bread", page="2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(result_links(body_of(response)), BREAD_RESULTS)

    # 검색: 검색하면 검색어가 기록에 남는다
    def test_f5_search_records_the_query(self):
        Query = query_model()
        before = Query.objects.count()
        self.assertFalse(Query.objects.filter(query_string="reykjavik").exists())
        self.search("reykjavik")
        self.assertEqual(Query.objects.count(), before + 1)
        self.assertTrue(Query.objects.filter(query_string="reykjavik").exists())
