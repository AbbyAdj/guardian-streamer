import inspect
import boto3
from mypy_boto3_kinesis.client import KinesisClient
from src.guardian import get_articles
from src.kinesis import publish_to_stream, NoPartitionKeyProvided

# TODO: USE PROPER LOGGING ESPECIALLY FOR API CALLS


class NoArticlesReturned(Exception):
    pass


def message_publisher(
    kinesis_client: KinesisClient, 
    search_term: str, 
    message_broker_ref: str, 
    **kwargs
):
    """Handles the api call to the Guardian API and publishes the results to a Kinesis stream.

    Args:
        kinesis_client (KinesisClient): A Kinesis client.
        search_term (str): The topic to be searched for.
        message_broker_ref (str): The name of the stream.

    Raises:
        NoArticlesReturned: Raised when there was no output from the API. Could be because there was an API error and the program exited but the error was handled.

    Returns:
        Dict[str, List]: Results detailing successful (shardId and sequenceNumber) and failed records (failed record).
    """
    articles = get_articles(search_term=search_term, date_from=kwargs.get("date_from"))
    if articles["results"] == 0:
        raise NoArticlesReturned("No articles were returned from the api call")

    sig = inspect.signature(publish_to_stream)
    kinesis_kwargs = {k: v for k, v in kwargs.items() if k in sig.parameters}
    # get the kwargs which are relevant to the broker function only
    try:
        broker_results = publish_to_stream(
            kinesis_client=kinesis_client,
            stream_name=message_broker_ref,
            records=articles["results"],
            **kinesis_kwargs
        )
        return broker_results
    except NoPartitionKeyProvided:  
        print("You must provide a partion key, please try again.")

    # TODO: INITIALIZE THE RETRY FOR FAILED RECORDS


if __name__ == "__main__":
    kinesis_client = boto3.client("kinesis")
    results = message_publisher(
        kinesis_client,
        "python",
        "test_stream",
        date_from="2025-09-01",
        partition_key="test_key",
    )
    from pprint import pprint

    pprint(results)
