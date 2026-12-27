from base.base_endpoint_test import BaseEndpointTest


class TestExportDeckFileEndpoint(BaseEndpointTest):
    def test_absent_language(self):
        assert self.do_post_export_deck_file({"words": [{"word": "Katze"}]}).status_code == 400

    def test_not_supported_language(self):
        assert self.do_post_export_deck_file({"words": [{"word": "katt"}], "language": "sv"}).status_code == 400

    def test_empty_words(self):
        assert self.do_post_export_deck_file({"words": [], "language": "de"}).status_code == 400

    def test_absent_words(self):
        assert self.do_post_export_deck_file({"language": "de"}).status_code == 400

    def test_word_data_of_wrong_type(self):
        assert self.do_post_export_deck_file({"words": ["Katze"], "language": "de"}).status_code == 400

    def test_incomplete_word_data(self):
        assert self.do_post_export_deck_file({"words": [{"word": "Katze"}], "language": "de"}).status_code == 400

    def test_malformed_json_body(self):
        response = self.app.post("/api/exportDeckFile", data="{not json", content_type="application/json")
        assert response.status_code == 400

    def test_german_deck_file_ok_response(self):
        self.assert_deck_file_generated("Katze", "de")

    def test_english_deck_file_ok_response(self):
        self.assert_deck_file_generated("cat", "en")

    def assert_deck_file_generated(self, word: str, language: str) -> None:
        response = self.do_post_generate_word_data({"word": word, "language": language})
        assert response.status_code == 200
        word_data = response.get_json()

        response = self.do_post_export_deck_file({"words": [word_data], "language": language})

        assert response.status_code == 200
        assert response.headers["Content-Type"] == "application/octet-stream"
        assert len(response.data) > 0
