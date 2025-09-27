from enum import Enum
from typing import Dict, List, TypedDict, TypeAlias


class StreamMode(str, Enum):
    provisioned = "PROVISIONED"
    on_demand = "ON_DEMAND"


class MessageRecord(TypedDict):
    webPublicationDate: str
    webTitle: str
    webUrl: str

Messages: TypeAlias = Dict[str, List[MessageRecord]]
