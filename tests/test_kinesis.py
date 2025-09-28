import pytest
from src.data_streamer.kinesis import create_stream, publish_to_stream

# TODO: Finish tests for create_stream, it's not important right now.

class TestPublishToStream:
    def test_returns_uploads_a_list_of_records(self, client_with_stream, example_article):
        result = publish_to_stream(client_with_stream, "test_stream", [example_article] * 2, "test_key")
        assert len(result["successful"]) == 2

    def test_returns_a_list_of_sequence_numbers_and_shard_id(self, client_with_stream, example_article):
        result = publish_to_stream(client_with_stream, "test_stream", [example_article] * 2, "test_key")
        for record in result["successful"]:
            assert "SequenceNumber" in record.keys() and record["SequenceNumber"] is not None
            assert "ShardId" in record.keys() and record["ShardId"] is not None

    def test_returns_same_number_of_records_as_input_list(self, client_with_stream, example_article):
        length = 3
        result = publish_to_stream(client_with_stream, "test_stream", [example_article] * length, "test_key")
        assert length == len(result["successful"]) + len(result["failed"])


    def test_returns_the_same_shard_id(self, client_with_stream, example_article):
        result = publish_to_stream(client_with_stream, "test_stream", [example_article] * 2, "test_key")
        successful = result["successful"]
        curr_id = successful[0]["ShardId"]
        for i in range(1, len(successful)):
            assert successful[i]["ShardId"] == curr_id
            curr_id = successful[i]["ShardId"]

    def test_returns_different_sequence_numbers(self, client_with_stream, example_article):
        result = publish_to_stream(client_with_stream, "test_stream", [example_article] * 2, "test_key")
        successful = result["successful"]
        curr_sequence_number = successful[0]["SequenceNumber"]
        for i in range(1, len(successful)):
            assert successful[i]["SequenceNumber"] != curr_sequence_number
            curr_sequence_number = successful[i]["SequenceNumber"]

    def test_returns_failed_records(self, kinesis_client, example_article):
        result = publish_to_stream(kinesis_client, "fake_stream", [example_article], "test_key")
        assert result["failed"][0] == example_article

    def test_handles_errors(self, kinesis_client, example_article):
        result = publish_to_stream(kinesis_client, "fake_stream", [example_article], "test_key")
        assert result["failed"][0] == example_article

class TestLogsByPublishToStream:
    @pytest.mark.it("")
    def test_returns_(self):
        pass




