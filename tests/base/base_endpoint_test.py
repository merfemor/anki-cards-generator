from abc import ABC
from typing import Any, TypeVar

from pydantic import BaseModel
from werkzeug.test import TestResponse

from base.base_app_test import BaseAppTest

ResponseModel = TypeVar("ResponseModel", bound=BaseModel)


class BaseEndpointTest(BaseAppTest, ABC):
    def do_post_generate_word_data(self, body: Any) -> TestResponse:
        return self.app.post("/api/generateWordData", json=body)

    def do_post_and_parse(self, endpoint: str, body: Any, response_model: type[ResponseModel]) -> ResponseModel:
        response = self.app.post(endpoint, json=body)
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "application/json"
        return response_model.model_validate(response.get_json())

    def do_post_export_deck_file(self, body: Any) -> TestResponse:
        return self.app.post("/api/exportDeckFile", json=body)
