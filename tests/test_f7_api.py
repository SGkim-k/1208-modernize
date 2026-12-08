"""F7 외부 연동 API — /api/v2/pages/ 응답의 항목 이름과 값이 그대로다.

기대값은 원본 서버에서 받아 저장한 notes/baseline/의 JSON 원문이다 (이 파일들은 고치지 않는다).
"""
import json

from tests.base import BASELINE, FeatureTestCase


def baseline(name):
    return json.loads((BASELINE / name).read_text(encoding="utf-8"))


class ApiTests(FeatureTestCase):
    def get_json(self, url):
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        return response.json()

    # 외부 API: 페이지 목록이 원본 응답과 같다 (total_count 30, 첫 쪽 20개)
    def test_f7_pages_list_matches_original(self):
        data = self.get_json("/api/v2/pages/")
        expected = baseline("api-pages-list.json")
        self.assertEqual(data["meta"], expected["meta"])
        self.assertEqual(len(data["items"]), 20)
        self.assertEqual(data, expected)

    # 외부 API: 항목 이름은 id · meta · title 뿐이다
    def test_f7_pages_list_item_keys(self):
        data = self.get_json("/api/v2/pages/")
        for item in data["items"]:
            self.assertEqual(sorted(item), ["id", "meta", "title"])
            self.assertEqual(
                sorted(item["meta"]),
                ["detail_url", "first_published_at", "html_url", "locale", "slug", "type"],
            )

    # 외부 API: 블로그 글만 걸러 보면 여섯 개다
    def test_f7_pages_filtered_by_blogpage(self):
        data = self.get_json("/api/v2/pages/?type=blog.BlogPage")
        self.assertEqual(data["meta"]["total_count"], 6)
        self.assertEqual(data, baseline("api-pages-blogpage.json"))

    # 외부 API: 홈 페이지 상세
    def test_f7_page_detail_for_home(self):
        data = self.get_json("/api/v2/pages/60/")
        self.assertEqual(data, baseline("api-pages-60-detail.json"))
        self.assertEqual(
            sorted(data["meta"]),
            [
                "alias_of", "detail_url", "first_published_at", "html_url", "locale", "parent",
                "search_description", "seo_title", "show_in_menus", "slug", "type",
            ],
        )

    # 외부 API: 이미지 목록 (total_count 37)
    def test_f7_images_list_matches_original(self):
        data = self.get_json("/api/v2/images/")
        self.assertEqual(data["meta"]["total_count"], 37)
        self.assertEqual(data, baseline("api-images-list.json"))

    # 외부 API: 문서 목록은 비어 있다
    def test_f7_documents_list_is_empty(self):
        data = self.get_json("/api/v2/documents/")
        self.assertEqual(data, baseline("api-documents-list.json"))
        self.assertEqual(data["meta"]["total_count"], 0)

    # 외부 API: 응답의 주소는 DB의 사이트 설정(127.0.0.1:8000)을 따른다
    def test_f7_urls_follow_the_site_record(self):
        data = self.get_json("/api/v2/pages/60/")
        self.assertEqual(data["meta"]["detail_url"], "http://127.0.0.1:8000/api/v2/pages/60/")
        self.assertEqual(data["meta"]["html_url"], "http://127.0.0.1:8000/")

    # 외부 API: 시작 주소(/api/v2/)는 없다
    def test_f7_api_root_is_not_found(self):
        self.assertEqual(self.client.get("/api/v2/").status_code, 404)
