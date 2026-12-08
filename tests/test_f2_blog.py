"""F2 블로그 — 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다.

기대값은 notes/keep.md 「블로그」, docs/features.md에 적은 원본 관찰값이다.
"""
import re

from tests.base import FeatureTestCase, body_of, hrefs, visible_text

POSTS_IN_ORDER = [
    "/blog/icelandic-baking/",
    "/blog/desserts-benefits/",
    "/blog/bread-circuses/",
    "/blog/joy-baking-soda/",
    "/blog/sliced-bread/",
    "/blog/wild-yeast/",
]
TAG_BUTTONS = [
    "/blog/tags/baking",
    "/blog/tags/dessert",
    "/blog/tags/fermentation",
    "/blog/tags/fire",
    "/blog/tags/grain",
    "/blog/tags/sandwich",
    "/blog/tags/soda",
    "/blog/tags/yeast",
]
POST_COUNT_BY_TAG = {
    "yeast": 3,
    "fermentation": 2,
    "grain": 2,
    "baking": 1,
    "dessert": 1,
    "fire": 1,
    "sandwich": 1,
    "soda": 1,
}


def post_links(markup):
    return hrefs(markup, r"/blog/[a-z-]+/")


class BlogTests(FeatureTestCase):
    # 블로그: 글 목록의 순서 (발행일 내림차순)
    def test_f2_post_list_order(self):
        response = self.client.get("/blog/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(post_links(body_of(response)), POSTS_IN_ORDER)

    # 블로그: 쪽 나눔이 없다
    def test_f2_post_list_has_no_pagination(self):
        response = self.client.get("/blog/", {"page": "2"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(post_links(body_of(response)), POSTS_IN_ORDER)

    # 블로그: 태그 단추 여덟 개
    def test_f2_tag_buttons(self):
        markup = body_of(self.client.get("/blog/"))
        self.assertEqual(hrefs(markup, r"/blog/tags/[a-z-]+"), TAG_BUTTONS)

    # 블로그: 태그 yeast를 누르면 그 태그의 글만 남는다
    def test_f2_yeast_tag_keeps_only_its_posts(self):
        response = self.client.get("/blog/tags/yeast/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            post_links(body_of(response)),
            ["/blog/wild-yeast/", "/blog/bread-circuses/", "/blog/joy-baking-soda/"],
        )

    # 블로그: 태그마다 남는 글의 수
    def test_f2_post_count_for_every_tag(self):
        for tag, expected in POST_COUNT_BY_TAG.items():
            with self.subTest(tag=tag):
                markup = body_of(self.client.get("/blog/tags/%s/" % tag))
                self.assertEqual(len(post_links(markup)), expected)

    # 블로그: 없는 태그는 블로그 목록으로 돌아가고 안내가 나온다
    def test_f2_unknown_tag_redirects_with_message(self):
        response = self.client.get("/blog/tags/nope/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/blog/")
        followed = self.client.get("/blog/tags/nope/", follow=True)
        self.assertIn('There are no blog posts tagged with &quot;nope&quot;', body_of(followed))

    # 블로그: 태그 루트 주소는 목록으로 돌아간다
    def test_f2_tag_root_redirects_to_list(self):
        response = self.client.get("/blog/tags/")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "/blog/")

    # 블로그: 글 상세에 저자 · 발행일 · 태그가 보인다
    def test_f2_post_detail_shows_author_date_and_tags(self):
        cases = [
            ("/blog/wild-yeast/", "Roberta Johnson", "Jan. 12, 2019", ["/blog/tags/yeast", "/blog/tags/fermentation"]),
            ("/blog/icelandic-baking/", "Lightnin' Hopkins", "March 21, 2019", ["/blog/tags/grain", "/blog/tags/fermentation"]),
        ]
        for path, author, date, tags in cases:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                markup = body_of(response)
                text = visible_text(markup)
                self.assertIn(author, text)
                self.assertIn(date, text)
                self.assertEqual(hrefs(markup, r"/blog/tags/[a-z-]+"), tags)
