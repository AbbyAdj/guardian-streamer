import inspect
import logging
import os
import boto3
from mypy_boto3_kinesis.client import KinesisClient
from data_streamer.guardian import get_articles
from data_streamer.kinesis import publish_to_stream, NoPartitionKeyProvided

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)-12s %(levelname)-8s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


class NoArticlesReturned(Exception):
    pass


def get_kinesis_client() -> KinesisClient:
    """Default dependency: real boto3 client."""
    return boto3.client("kinesis")


def message_publisher(
    search_term: str,
    message_broker_ref: str,
    partition_key: str,
    date_from: str | None = None,
    kinesis_client=None,
):
    """Handles the api call to the Guardian API and publishes the results to a Kinesis stream.

    Args:
        kinesis_client (KinesisClient, optional): A Kinesis client. Default will be provided if none given. Omit for CLI. \n
        search_term (str): The topic to be searched for. \n
        message_broker_ref (str): The name of the stream. \n
        date_from (str, optional): A date to start the search from till date. Format is "YYYY-MM-DD" \n
        partition_key (str): The partition key to be used in hashing to shards. \n

    Raises:
        NoArticlesReturned: Raised when there was no output from the API. Could be because there was an API error and the program exited but the error was handled. \n

    Returns:
        List: Results detailing failed records. \n
    """

    GUARDIAN_API_KEY = os.environ.get("GUARDIAN_API_KEY")

    if not GUARDIAN_API_KEY:
        raise RuntimeError(
            "No value defined for the guardian api key. Please export this as an environment variable or set one in your .env file"
        )

    if partition_key == "":
        # might not be needed, confirm this then write tests for this
        raise NoPartitionKeyProvided(
            "You must provide a valid partion key, please try again."
        )

    if kinesis_client is None:
        kinesis_client = get_kinesis_client()

    articles = get_articles(
        search_term=search_term, date_from=date_from, guardian_api_key=GUARDIAN_API_KEY
    )

    if len(articles["results"]) == 0:
        raise NoArticlesReturned("No articles were returned from the api call")

    try:
        retries = 2
        retry = 0
        failed_records = []
        while retry <= retries:
            broker_results = publish_to_stream(
                kinesis_client=kinesis_client,
                stream_name=message_broker_ref,
                records=articles["results"],
                partition_key=partition_key,
            )

            failed_records = broker_results["failed"]

            if len(failed_records) == 0:
                logger.info("All records have been successfully pushed to the stream")
                return failed_records

            if retry == retries:
                break

            retry += 1

            logger.info(
                "%s record(s) failed to push. Initializing retry %s/%s",
                len(failed_records),
                retry,
                retries,
            )

        return failed_records

    except Exception:
        logger.error("There was an unknown error.", exc_info=True)


if __name__ == "__main__":
    results = message_publisher(
        search_term="python",
        message_broker_ref="test-stream",
        date_from="2025-09-20",
        partition_key="test_key",
    )

    # pprint(results)
