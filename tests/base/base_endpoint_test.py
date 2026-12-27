from abc import ABC
from typing import Any

from werkzeug.test import TestResponse

from base.base_app_test import BaseAppTest


class BaseEndpointTest(BaseAppTest, ABC):
    def do_post_generate_word_data(self, body: Any) -> TestResponse:
        return self.app.post("/api/generateWordData", json=body)

    def do_post_export_deck_file(self, body: Any) -> TestResponse:
        return self.app.post("/api/exportDeckFile", json=body)
