import json
from typing import Dict, List
from mypy_boto3_kinesis.client import KinesisClient
from src.data_streamer.utils.types import StreamMode

# TODO: ADD LOGS FOR THE EXCEPTIONS

class NoPartitionKeyProvided(Exception):
    pass


def create_stream(
    kinesis_client: KinesisClient,
    stream_name: str,
    stream_mode: StreamMode,
    shard_count: int = 1,
    *tags
):
    """Creates a kinesis stream

    Args:
        kinesis_client (KinesisClient): A kinesis client.
        stream_name (str): The name of the stream.
        stream_mode (PROVISIONED | ON_DEMAND, StreamMode): The mode of the stream.
        shard_count (int, optional): The number of shards for the stream. Defaults to 1.
    """
    try:
        kinesis_client.create_stream(
            StreamName=stream_name,
            ShardCount=shard_count,
            StreamModeDetails={"StreamMode": stream_mode.value},
        )
    except kinesis_client.exceptions.ResourceInUseException as e:
        print("The resource is not available for this operation. For successful operation, the resource must be in the ACTIVE state.")

    except kinesis_client.exceptions.LimitExceededException as e:
        print("The requested resource exceeds the maximum number allowed, or the number of concurrent stream requests exceeds the maximum number allowed.")

    except kinesis_client.exceptions.InvalidArgumentException as e:
        print("A specified parameter exceeds its restrictions, is not supported, or can't be used. For more information, see the returned message.")


def publish_to_stream(
    kinesis_client: KinesisClient,
    stream_name: str,
    records: List,
    partition_key: str,
) -> Dict[str, List]:
    """Publishes records to a kinesis stream.

    Args:
        kinesis_client (KinesisClient): A kinesis client
        stream_name (str): The name of the stream to publish to 
        records (list): A list of records
        partition_key (str): The partition key to be used in hashing to shards. 

    Raises:
        NoPartitionKeyProvided: If the partition key value is None, the error will be raised.

    Returns:
        Dict[str, List]: A dict of successful and failed put actions. The successful list contains the shardId and sequenceNumber. The failed list contains the failed record.
    """
    if not partition_key:
        # might not be needed, confirm this then write test for this
        raise NoPartitionKeyProvided("You must provide a valid partion key, please try again.")
    
    if len(records) == 0:
        return # TODO: Log appropriate error
    
    output = {"successful": [], "failed": []}
    for record in records:
        # Used put_record instead of put_records cause the latter does not give enough info to be able to retry
        # failed records.
        try:
            response = kinesis_client.put_record(
                StreamName=stream_name,
                Data=json.dumps(record).encode("utf-8"),
                PartitionKey=partition_key,
                # SequenceNumberForOrdering="string",
                # StreamARN="string",
            )
            output["successful"].append(
                {
                    "SequenceNumber": response["SequenceNumber"], 
                    "ShardId": response["ShardId"]
                 }
            )
        except kinesis_client.exceptions.ResourceNotFoundException as e:
            output["failed"].append(record)
        except kinesis_client.exceptions.ProvisionedThroughputExceededException as e:
            output["failed"].append(record)

    return output


if __name__ == "__main__":
    pass
