from pathlib import Path
import subprocess
import typer
from typing_extensions import Annotated
from src.data_streamer.utils.types import StreamMode
from src.data_streamer.main import message_publisher
import rich
import questionary

app = typer.Typer(pretty_exceptions_show_locals=False, pretty_exceptions_short=False)
terraform_dir = Path(__file__).parent / "terraform/environments/prod"

# ASK IF BROKER EXISTS/ IF THEY WANT TO CREATE A NEW DATA STREAM
# IF YES:
    # CREATE PROD.HCL, ASK  FOR BACKEND BUCKET NAME, KEY & REGION (MUST BE CREATED BEFOREHAND)
    # PROMPT FOR VARIABLES:
        # PROJECT NAME: COULD BE ANYTHING, JUST NEED ONE FOR THE STREAM NAME
        # REPO LINK: DEFAULTS TO THE ONE FROM THE PROJECT
        # STREAM NAME: ACTUAL NAME OF THE STREAM
        # STREAM MODE: ON_DEMAND / PROVISIONED
    # RUN TERRAFORM COMMANDS (USE SUBPROCESS)
        # terraform init -backend-config.......k,v pairs
        # terraform plan
        # terraform apply -auto-approve if they are happy

@app.command(name="setup-infra")
def setup_terraform():
    rich.print("Prepare details for backend s3 storage")

    bucket = typer.prompt("Enter the bucket name for the backend tfstate storage...", default="abby-123")
    key = typer.prompt("Enter the name of the tfstate file. If one is not chosen, it will default to terraform/terraform.tfstate", default="terraform/terraform.tfstate")
    region = typer.prompt("Enter your aws region",  default="eu-west-2")
    print_stdout = questionary.select(
        "Would you like all outputs to be printed to the console?",
        choices = ["Yes", "No"]).ask()

    backend_config = [
        f"-backend-config=bucket={bucket}", 
        f"-backend-config=key={key}", 
        f"-backend-config=region={region}"]
    
    rich.print("Beginning Terraform init.....")

    init_result = subprocess.run(
        args=["terraform", "init", *backend_config], 
        cwd=terraform_dir,
        stdout= subprocess.PIPE,
        text = True,
        check=True
        )

    if print_stdout == "Yes":
        print(init_result.stdout)
    else:
        rich.print("Terraform has been successfully initialised!")
    
    project_name = typer.prompt("Enter the project name. This would be appended to the stream name...", default="project")
    repo_link = typer.prompt("Enter the link to the repo, if one is not provided, the creator's repo will be used as a tag value", default="")
    stream_name = typer.prompt("Enter the name of the stream...", default="stream")
    stream_mode = questionary.select(
        "Choose one of the stream modes available",
        choices = [mode.value for mode in StreamMode]
                                            ).ask()
    
    vars = [
        f"-var=project_name={project_name}",
        f"-var=stream_name={stream_name}",
        f"-var=stream_mode={stream_mode}"
    ]
    
    if repo_link != "":
        vars.append(f"-var=repo_link={repo_link}")

    rich.print("Beginning Terraform plan.....")

    plan_result = subprocess.run(
        args=["terraform", "plan", *vars],
        cwd=terraform_dir,
        stdout= subprocess.PIPE,
        text = True,
        check=True
    )

    if print_stdout == "Yes":
        print(plan_result.stdout)
    else:
        rich.print("All resouces are ready to be set up!")

    apply_question = questionary.select(
        "Are you happy to proceed with setting up the infrastructure?",
        choices = ["Yes", "No"]).ask()
    
    if apply_question == "No":
        rich.print("The process has been cancelled.")

    else:
        apply_result = subprocess.run(
            args=["terraform", "apply", "--auto-approve", *vars],
            cwd=terraform_dir,
            stdout= subprocess.PIPE,
            text = True,
            check=True
        )
        if print_stdout == "Yes":
            print(apply_result.stdout)
        else:
            rich.print("Your infrastructure has been set up successfully!")


@app.command(name="teardown-infra")
def destroy_terraform():
    project_name = typer.prompt("Enter the project name...", default="project")
    repo_link = typer.prompt("Enter the link to the repo, if one is not provided, the creator's repo will be used as a tag value", default="")
    stream_name = typer.prompt("Enter the name of the stream...", default="stream")
    stream_mode = questionary.select(
        "Which stream mode did you use for the stream",
        choices = [mode.value for mode in StreamMode]
                                            ).ask()
    
    vars = [
        f"-var=project_name={project_name}",
        f"-var=stream_name={stream_name}",
        f"-var=stream_mode={stream_mode}"
    ]
    
    if repo_link != "":
        vars.append(f"-var=repo_link={repo_link}")

    destroy = questionary.select(
        "Are you sure you want to destroy ALL infrastructure?",
        choices = ["Yes", "No"]).ask()
    
    if destroy == "No":
        rich.print("Cancelling process....")
        return
    
    result = subprocess.run(
        args=["terraform", "destroy", "--auto-approve", *vars], 
        cwd=terraform_dir,
        stdout= subprocess.PIPE,
        stderr= subprocess.PIPE,
        text = True,
        check=True
        )

    if result.returncode == 0:
        rich.print("All resources have been torn down.")
    else:
        print(result.stderr)
    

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