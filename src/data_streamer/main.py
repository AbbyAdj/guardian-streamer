import inspect
import boto3
from mypy_boto3_kinesis.client import KinesisClient
from src.data_streamer.guardian import get_articles
from src.data_streamer.kinesis import publish_to_stream, NoPartitionKeyProvided

# TODO: USE PROPER LOGGING ESPECIALLY FOR API CALLS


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
    kinesis_client = None, 
):
    """Handles the api call to the Guardian API and publishes the results to a Kinesis stream.

    Args: \n
        kinesis_client (KinesisClient, optional): A Kinesis client. Default will be provided if none given. Omit for CLI. \n
        search_term (str): The topic to be searched for. \n
        message_broker_ref (str): The name of the stream. \n
        date_from (str, optional): A date to start the search from till date. Format is "YYYY-MM-DD" \n
        partition_key (str): The partition key to be used in hashing to shards. \n

    Raises: \n
        NoArticlesReturned: Raised when there was no output from the API. Could be because there was an API error and the program exited but the error was handled. \n

    Returns: \n
        Dict[str, List]: Results detailing successful (shardId and sequenceNumber) and failed records (failed record). \n
    """

    if kinesis_client is None:
        kinesis_client = get_kinesis_client()

    articles = get_articles(search_term=search_term, date_from=date_from)

    if articles["results"] == 0:
        raise NoArticlesReturned("No articles were returned from the api call")

    try:
        broker_results = publish_to_stream(
            kinesis_client=kinesis_client,
            stream_name=message_broker_ref,
            records=articles["results"],
            partition_key=partition_key
        )
        return broker_results
    except NoPartitionKeyProvided:  
        print("You must provide a partion key, please try again.")

    # TODO: INITIALIZE THE RETRY FOR FAILED RECORDS


if __name__ == "__main__":
    kinesis_client = boto3.client("kinesis")
    results = message_publisher(
        kinesis_client=kinesis_client,
        search_term="python",
        message_broker_ref="test-stream",
        date_from="2025-09-01",
        partition_key="test_key",
    )
    from pprint import pprint

    pprint(results)
