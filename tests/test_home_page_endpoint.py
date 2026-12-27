from base.base_app_test import BaseAppTest


class TestHomePage(BaseAppTest):
    def test_home_page_ok_response(self):
        assert self.app.get("/").status_code == 200
