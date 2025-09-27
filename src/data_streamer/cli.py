import typer
from src.data_streamer.main import message_publisher
import rich

app = typer.Typer()

@app.command()
def return_results(search_term: str, message_broker_ref: str, partition_key: str, date_from: str | None = None):
    broker_results =  message_publisher(search_term, message_broker_ref, partition_key, date_from)
    rich.print(broker_results)


if __name__ == "__main__":
    app()