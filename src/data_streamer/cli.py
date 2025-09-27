import typer
from typing_extensions import Annotated
from src.data_streamer.main import message_publisher
import rich

app = typer.Typer(pretty_exceptions_show_locals=False, pretty_exceptions_short=False)

@app.command(name="stream-data")
def return_results(
    search_term: str = typer.Option(..., "--search-term", "-s", help="The search term for the Guardian articles"), 
    message_broker_ref: str = typer.Option(..., "--broker-ref", "-b", help="The name of the message broker to publish to"), 
    partition_key: str = typer.Option(..., "--partition-key", "-p", help="The partition key for the message broker"), 
    date_from: str | None = typer.Option(None, "--date-from", "-d", help="The date from which to start checking for articles"),
    ):

    broker_results =  message_publisher(search_term, message_broker_ref, partition_key, date_from)
    
    rich.print(broker_results)


if __name__ == "__main__":
    app()