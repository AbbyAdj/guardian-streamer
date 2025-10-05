import json
import logging
from typing import Dict, List
from mypy_boto3_kinesis.client import KinesisClient
from src.data_streamer.utils.types import StreamMode


class NoPartitionKeyProvided(Exception):
    pass


logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)-12s %(levelname)-8s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def create_stream(
    kinesis_client: KinesisClient,
    stream_name: str,
    stream_mode: StreamMode,
    shard_count: int = 1,
    *tags,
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
        print(
            "The resource is not available for this operation. For successful operation, the resource must be in the ACTIVE state."
        )

    except kinesis_client.exceptions.LimitExceededException as e:
        print(
            "The requested resource exceeds the maximum number allowed, or the number of concurrent stream requests exceeds the maximum number allowed."
        )

    except kinesis_client.exceptions.InvalidArgumentException as e:
        print(
            "A specified parameter exceeds its restrictions, is not supported, or can't be used. For more information, see the returned message."
        )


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
        # might not be needed, confirm this then write tests for this
        raise NoPartitionKeyProvided(
            "You must provide a valid partion key, please try again."
        )

    output = {"successful": [], "failed": []}

    if len(records) == 0:
        logger.warning(
            "There are no records to push to the stream. Review and try again"
        )
        return output

    for ind, record in enumerate(records):
        # Used put_record instead of put_records cause the latter does not give enough info to be able to retry
        # failed records.
        ind+=1
        
        logger.info("Record %s: Preparing to push to the stream", ind)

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
                    "ShardId": response["ShardId"],
                }
            )
            logger.info("Record %s: Record has been pushed to the stream", ind)


        except kinesis_client.exceptions.ResourceNotFoundException as e:
            logger.error(
                "Record %s: The requested resource could not be found. The stream might not be specified correctly.",
                ind,
                exc_info=True,
            )
            output["failed"].append(record)

        except kinesis_client.exceptions.ProvisionedThroughputExceededException as e:
            logger.error(
                "Record %s: The request rate for the stream is too high, or the requested data is too large for the available throughput.",
                ind,
                exc_info=True,
            )
            output["failed"].append(record)

        except Exception as e:
            logger.error(
                "Record %s: There was an unknown error during the program's run", 
                ind,
                exc_info=True
            )
            output["failed"].append(record)
    
    logger.info(
        "The process has completed running %s record(s). %s record(s) have been successfully pushed. %s record(s) need(s) to be reviewed.",
        len(output["successful"]) + len(output["failed"]),
        len(output["successful"]),
        len(output["failed"]),
    )
    return output


if __name__ == "__main__":
    import boto3

    x = publish_to_stream(boto3.client("kinesis"), "test", ["stuff", "2", "3"], "test_key")
