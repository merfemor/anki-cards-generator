from base.base_endpoint_test import BaseEndpointTest


class TestGenerateWordDataEndpoint(BaseEndpointTest):
    def test_absent_word(self):
        assert self.do_post_generate_word_data({"language": "de"}).status_code == 400

    def test_blank_word(self):
        assert self.do_post_generate_word_data({"word": "   ", "language": "de"}).status_code == 400

    def test_word_of_wrong_type(self):
        assert self.do_post_generate_word_data({"word": 42, "language": "de"}).status_code == 400

    def test_hints_of_wrong_type(self):
        assert self.do_post_generate_word_data({"word": "Katze", "hints": "cat", "language": "de"}).status_code == 400

    def test_absent_language(self):
        assert self.do_post_generate_word_data({"word": "Katze"}).status_code == 400

    def test_not_supported_language(self):
        assert self.do_post_generate_word_data({"word": "katt", "language": "sv"}).status_code == 400

    def test_malformed_json_body(self):
        response = self.app.post("/api/generateWordData", data="{not json", content_type="application/json")
        assert response.status_code == 400
