import pytest
from unittest.mock import Mock, patch
from src.data_streamer.main import message_publisher, NoArticlesReturned


class TestMessagePublisher:

    @pytest.mark.skip("")
    def test_raises_error_for_missing_guardian_key(self):
        pass
    
    def test_returns_empty_list_for_successful_pushes_to_stream(
        self, mock_requests_200, client_with_stream
    ):
        results = message_publisher(
            search_term="test",
            message_broker_ref="test_stream",
            partition_key="test_key",
            kinesis_client=client_with_stream,
        )

        assert results == []

    def test_returns_non_empty_list_if_some_failed_records(
        self, mock_requests_200, client_with_stream
    ):
        results = message_publisher(
            search_term="test",
            message_broker_ref="fake_stream",
            partition_key="test_key",
            kinesis_client=client_with_stream,
        )

        assert results != []
        assert len(results) == 1
        assert len(results) > 0 

    def test_raises_error_if_no_articles_returned(self, mock_requests_404, client_with_stream):
        with pytest.raises(NoArticlesReturned):
            message_publisher(
                search_term="test",
                message_broker_ref="test_stream",
                partition_key="test_key",
                kinesis_client=client_with_stream,    
            )

    @pytest.mark.skip
    def test_handles_no_partition_key_provided_error(self):
        pass
