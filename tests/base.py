"""기능 중심 테스트의 공통 부품.

기준은 원본 앱(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)이 실제로 낸 결과다.
같은 테스트가 원본과 목표 판 양쪽에서 돌아야 하므로 Wagtail 모듈을 직접 가져오지 않고
Django의 `apps.get_model`만 쓴다. 테스트 DB는 메모리에 따로 만들어지므로 실제 DB(bakerydemodb)는 바뀌지 않는다.
"""
import atexit
import datetime as dt
import hashlib
import html
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

import bakerydemo.locations.models as location_models

REPO = Path(__file__).resolve().parent.parent
FIXTURE = REPO / "bakerydemo" / "base" / "fixtures" / "bakerydemo.json"
FIXTURE_MEDIA = REPO / "bakerydemo" / "base" / "fixtures" / "media"
BASELINE = REPO / "notes" / "baseline"

# 시각에 따라 달라지는 매장 영업 상태를 고정하는 시각 (2026-12-07은 월요일)
MON_10 = dt.datetime(2026, 12, 7, 10, 0)
MON_03 = dt.datetime(2026, 12, 7, 3, 0)
FRI_10 = dt.datetime(2026, 12, 11, 10, 0)
SUN_23 = dt.datetime(2026, 12, 6, 23, 0)

_media_dir = None


def _media_root():
    """원본 이미지를 임시 폴더로 복사해, 렌디션이 저장소의 media 폴더에 쓰이지 않게 한다."""
    global _media_dir
    if _media_dir is None:
        _media_dir = tempfile.mkdtemp(prefix="bakerydemo-test-media-")
        shutil.copytree(FIXTURE_MEDIA / "original_images", Path(_media_dir) / "original_images")
        atexit.register(shutil.rmtree, _media_dir, True)
    return _media_dir


def model(app_label, name):
    return apps.get_model(app_label, name)


def query_model():
    """검색 기록 모델. 원본은 wagtailsearch, 새 판은 search_promotions 앱에 있다."""
    try:
        return apps.get_model("wagtailsearch", "Query")
    except LookupError:
        return apps.get_model("wagtailsearchpromotions", "Query")


def visible_text(markup):
    markup = re.sub(r"<(script|style).*?</\1>", "", markup, flags=re.S)
    markup = re.sub(r"<[^>]+>", " ", markup)
    return re.sub(r"\s+", " ", html.unescape(markup)).strip()


def text_digest(markup):
    return hashlib.sha256(visible_text(markup).encode("utf-8")).hexdigest()[:16]


def body_of(response):
    return response.content.decode("utf-8")


def hrefs(markup, pattern):
    return re.findall(r'href="(%s)"' % pattern, markup)


@contextmanager
def frozen_now(moment):
    class FixedDateTime(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return moment

    with mock.patch.object(location_models, "datetime", FixedDateTime):
        yield


class FeatureTestCase(TestCase):
    """원본 예제 데이터(페이지 31 · 이미지 37)를 테스트 DB에 올린 TestCase."""

    index_search = False

    @classmethod
    def setUpClass(cls):
        cls._media_override = override_settings(MEDIA_ROOT=_media_root())
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()

    @classmethod
    def setUpTestData(cls):
        # 설치할 때 자동으로 생기는 기본 사이트 · 페이지를 지우고 예제 데이터를 올린다(load_initial_data와 같은 순서).
        site_model = model("wagtailcore", "Site")
        page_model = model("wagtailcore", "Page")
        site_model.objects.filter(hostname="localhost").delete()
        page_model.objects.filter(title="Welcome to your new Wagtail site!").delete()
        call_command("loaddata", str(FIXTURE), verbosity=0)
        if cls.index_search:
            call_command("update_index", verbosity=0)
