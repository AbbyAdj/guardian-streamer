import os
from pprint import pprint
from datetime import date, datetime
import logging
from dotenv import load_dotenv
import requests
from src.data_streamer.utils.types import Messages, MessageRecord

load_dotenv(override=True)

GUARDIAN_ENDPOINT = "https://content.guardianapis.com/search"
GUARDIAN_API_KEY = os.environ.get("GUARDIAN_API_KEY")

if not GUARDIAN_API_KEY:
    raise RuntimeError(
        "No value defined for the guardian api key. Please export this as an environment variable or set one in your .env file"
    )

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(name)-12s %(levelname)-8s %(message)s",
    datefmt='%Y-%m-%d %H:%M:%S',
    )

def get_articles(search_term: str, date_from: str | None = None) -> Messages:
    """Get all articles from the Guardian api and returns up to ten most recent results.

    Args:
        search_term (str): The topic to be searched for
        date_from (str | None, optional): The date to start searching from. e.g. 2025-10-16. 
                                          If not provided, api call will return recent values till past dates.Defaults to None.

    Returns:
        Messages (Dict[str, List[MessageRecord]]): A dict of key results to value, list of results
    """
    if not search_term:
        raise ValueError("Please provide an appropriate string value for the search term")
    
    output = {"results": []}

    query_params = {"api-key": GUARDIAN_API_KEY, "q": search_term, "order-by": "newest"}
    # TODO Validate the date_from input

    if date_from:
        query_params.update({"from-date": date_from})
        
    try:
        response = requests.get(url=GUARDIAN_ENDPOINT, params=query_params, timeout=15)
        response.raise_for_status()

        if response.status_code != 200:
            logger.error("There was an error during the api call", exc_info=True)
            return output
        
        data = response.json()
        results = data["response"]["results"]

        for record in results:
            output_record: MessageRecord = {
                "webPublicationDate": record["webPublicationDate"],
                "webTitle": record["webTitle"],
                "webUrl": record["webUrl"],
            }
            output["results"].append(output_record)
        logger.info(" %s article(s) have been retrived successfully.", len(output["results"]))
        return output
    except requests.exceptions.RequestException as e:
        logger.error("There was an error during the api call", exc_info=True)
        return output
    except Exception as e:
        logger.error("There was an unknown error during the program's run", exc_info=True)
        return output


if __name__ == "__main__":
    x = get_articles("food")
    # pprint(x)
