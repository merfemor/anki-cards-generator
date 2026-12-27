from abc import ABC
from typing import Any

from base.base_app_test import BaseAppTest
from werkzeug.test import TestResponse


class BaseEndpointTest(BaseAppTest, ABC):
    endpoint: str

    def do_request(self, body: Any) -> TestResponse:
        return self.app.post(self.endpoint, json=body)

    def test_absent_language(self):
        assert self.do_request({"word": "Katze"}).status_code == 400

    def test_not_supported_language(self):
        assert self.do_request({"word": "katt", "language": "sv"}).status_code == 400

    def test_malformed_json_body(self):
        response = self.app.post(self.endpoint, data="{not json", content_type="application/json")
        assert response.status_code == 400
