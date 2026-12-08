"""F6 문의 — 문의를 보내면 감사 화면이 뜬다.

기대값은 원본 앱에서 관찰한 값이다 (notes/keep.md 「문의」, docs/features.md).
브라우저에서 CSRF 토큰을 포함해 보냈을 때의 동작은 사용자 확인이 필요하다 (테스트 클라이언트는 CSRF 검사를 하지 않는다).
"""
import re

from django.core import mail

from tests.base import FeatureTestCase, body_of, model, visible_text

FIELD_NAMES = ["subject", "your_name", "your_email", "purpose", "body"]
PURPOSES = ["Comment", "Question", "Feedback"]
VALID = {
    "subject": "Test subject",
    "your_name": "Tester",
    "your_email": "tester@example.com",
    "purpose": "Comment",
    "body": "Hello",
}


class ContactTests(FeatureTestCase):
    def submissions(self):
        return model("wagtailforms", "FormSubmission").objects.count()

    # 문의: 폼에 항목 다섯 개가 있다
    def test_f6_form_has_five_required_fields(self):
        response = self.client.get("/contact-us/")
        self.assertEqual(response.status_code, 200)
        markup = body_of(response)
        form = re.search(r'<form action="/contact-us/" method="POST".*?</form>', markup, re.S).group(0)
        names = re.findall(r'<(?:input|textarea|select)[^>]*name="([^"]*)"', form)
        self.assertEqual([n for n in names if n != "csrfmiddlewaretoken"], FIELD_NAMES)
        self.assertEqual(len(re.findall(r"required", form)) >= 5, True)

    # 문의: 목적 드롭다운은 세 가지다
    def test_f6_purpose_choices(self):
        markup = body_of(self.client.get("/contact-us/"))
        self.assertEqual(re.findall(r'<option[^>]*value="([^"]*)"', markup), PURPOSES)

    # 문의: 빈 폼은 필수 항목 오류와 함께 폼이 다시 나오고, 접수도 메일도 없다
    def test_f6_empty_submission_shows_errors(self):
        before = self.submissions()
        response = self.client.post("/contact-us/", {})
        self.assertEqual(response.status_code, 200)
        self.assertIn("This field is required", body_of(response))
        self.assertEqual(self.submissions(), before)
        self.assertEqual(len(mail.outbox), 0)

    # 문의: 잘못된 이메일은 접수되지 않는다
    def test_f6_invalid_email_is_rejected(self):
        before = self.submissions()
        data = dict(VALID, your_email="bad")
        response = self.client.post("/contact-us/", data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.submissions(), before)
        self.assertEqual(len(mail.outbox), 0)

    # 문의: 문의를 보내면 감사 화면이 뜬다
    def test_f6_valid_submission_shows_thank_you(self):
        response = self.client.post("/contact-us/", VALID)
        self.assertEqual(response.status_code, 200)
        text = visible_text(body_of(response))
        self.assertIn("Thanks!", text)
        self.assertIn("We've received your message and will get back to you shortly.", text)

    # 문의: 정상 제출은 접수 기록을 한 건 늘리고 메일을 한 통 만든다
    def test_f6_valid_submission_is_saved_and_mailed(self):
        before = self.submissions()
        self.client.post("/contact-us/", VALID)
        self.assertEqual(self.submissions(), before + 1)
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual(message.subject, "Contact message from Wagtail Demo site")
        self.assertEqual(message.to, ["us@example.com"])
        self.assertEqual(message.from_email, "you@example.com")
