from typing import List
import pytest
from unittest.mock import Mock, patch
from requests.exceptions import Timeout
from src.guardian import get_articles
from src.utils.types import Messages, MessageRecord


class TestGetArticles:
    search_item = "random-search-item"
    date_from = "2025-01-01"

    def test_returns_empty_results_list_if_not_200_status_code(self, mock_requests_404):
        result = get_articles(self.search_item)
        assert result == {"results": []}
        assert result["results"] == []

    def test_returns_empty_results_list_for_exceptions(self, mock_requests_timeout):
        result = get_articles(self.search_item)
        
        assert result["results"] == []
    

    def test_returns_right_type_for_results(self, mock_requests_200):
        result = get_articles(self.search_item)
        assert isinstance(result["results"], list)
        first_record = result["results"][0]
        assert set(first_record.keys()) == {"webPublicationDate", "webTitle", "webUrl"}

    def test_returns_results_list_for_successful_get(self, mock_requests_200):
        result = get_articles(self.search_item, self.date_from)
        assert result["results"] == [{
            "webPublicationDate": "2022-10-21T14:06:14Z",
            "webTitle": "Russia-Ukraine war latest: what we know on day 240 of the invasion",
            "webUrl": "https://www.theguardian.com/world/2022/oct/21/russia-ukraine-war-latest-what-we-know-on-day-240-of-the-invasion",
        }]
        assert len(result["results"]) == 1

    def test_returns_results_if_no_date_from_provided(self, mock_requests_200):
        result = get_articles(self.search_item)

        assert len(result["results"]) == 1

    def test_raises_error_if_search_item_is_not_valid(self, mock_requests_200):
        with pytest.raises(ValueError):
            get_articles(search_term=None) # type: ignore

    @pytest.mark.skip("")
    def test_returns_error_for_wrong_input_for_date_from(self, mock_requests_200):
        pass


class TestLogsByGetArticles:
    def test_logs_errors_for_request_exceptions(self, mock_requests_404):
        pass

    def test_logs_errors_for_other_exceptions(self, mock_requests_200):
        pass

