import json
import os
from unittest.mock import Mock, patch
import pytest
import boto3
from moto import mock_aws
from requests.exceptions import Timeout


# VARS
@pytest.fixture
def example_article():
    return {
                "webPublicationDate": "2022-10-21T14:06:14Z",
                "webTitle": "Russia-Ukraine war latest: what we know on day 240 of the invasion",
                "webUrl": "https://www.theguardian.com/world/2022/oct/21/russia-ukraine-war-latest-what-we-know-on-day-240-of-the-invasion",
            }

# MOCKS & FIXTURES FOR REQUESTS

GUARDIAN_REQUESTS_PATH = "src.data_streamer.guardian.requests.get"

@pytest.fixture
def mock_requests_200():
    with patch(GUARDIAN_REQUESTS_PATH) as mock:
        mock_get = mock.return_value
        mock_get.status_code = 200
        mock_get.json.return_value = {
            "response": {
                "status": "ok",
                "userTier": "developer",
                "total": 1,
                "startIndex": 1,
                "pageSize": 10,
                "currentPage": 1,
                "pages": 1,
                "orderBy": "newest",
                "results": [
                    {
                        "id": "world/2022/oct/21/russia-ukraine-war-latest-what-we-know-on-day-240-of-the-invasion",
                        "type": "article",
                        "sectionId": "world",
                        "sectionName": "World news",
                        "webPublicationDate": "2022-10-21T14:06:14Z",
                        "webTitle": "Russia-Ukraine war latest: what we know on day 240 of the invasion",
                        "webUrl": "https://www.theguardian.com/world/2022/oct/21/russia-ukraine-war-latest-what-we-know-on-day-240-of-the-invasion",
                        "apiUrl": "https://content.guardianapis.com/world/2022/oct/21/russia-ukraine-war-latest-what-we-know-on-day-240-of-the-invasion",
                        "isHosted": False,
                        "pillarId": "pillar/news",
                        "pillarName": "News",
                    }
                ],
            }
        }
        yield mock_get


@pytest.fixture
def mock_requests_404():
    with patch(GUARDIAN_REQUESTS_PATH) as mock:
        mock_get = mock.return_value
        mock_get.status_code = 404
        yield mock_get


@pytest.fixture
def mock_requests_timeout():
    with patch(GUARDIAN_REQUESTS_PATH) as mock:
        mock.side_effect = Timeout()
        yield mock


# MOCKS & FIXTURES FOR KINESIS


@pytest.fixture(scope="function")
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SECURITY_TOKEN"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"
    os.environ["AWS_DEFAULT_REGION"] = "us-east-1"


@pytest.fixture(scope="function")
def kinesis_client(aws_credentials):
    """
    Return a mocked Kinesis client
    """
    with mock_aws():
        yield boto3.client("kinesis", region_name="us-east-1")


@pytest.fixture
def client_with_stream(kinesis_client):
    kinesis_client.create_stream(
        StreamName="test_stream",
        ShardCount=3,
        StreamModeDetails={"StreamMode": "PROVISIONED"},
        Tags={"test": "True"},
    )
    yield kinesis_client


@pytest.fixture
def client_with_record(kinesis_client, example_article):
    kinesis_client.put_record(
        StreamName="test_stream",
        Data=json.dumps(example_article).encode("utf-8"),
        PartitionKey="test_key",
    )
    yield kinesis_client

