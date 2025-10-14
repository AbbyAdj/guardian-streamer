from pathlib import Path
import subprocess
import typer
from typing_extensions import Annotated
from src.data_streamer.utils.types import StreamMode
from src.data_streamer.main import message_publisher
import rich
import questionary
from yaspin import yaspin
from questionary import Style

app = typer.Typer(pretty_exceptions_show_locals=False, pretty_exceptions_short=False)


@app.command(name="stream-data")
def return_results(
    search_term: str = typer.Option(
        ..., "--search-term", "-s", help="The search term for the Guardian articles"
    ),
    message_broker_ref: str = typer.Option(
        ..., "--broker-ref", "-b", help="The name of the message broker to publish to"
    ),
    partition_key: str = typer.Option(
        ..., "--partition-key", "-p", help="The partition key for the message broker"
    ),
    date_from: str | None = typer.Option(
        None,
        "--date-from",
        "-d",
        help="The date from which to start checking for articles",
    ),
):
    message_publisher(
        search_term, message_broker_ref, partition_key, date_from
    )

if __name__ == "__main__":
    app()


# ALL FEATURES COMMENTED OUT BELOW ARE TO BE IMPLEMENTED LATER DUE TO TIME CONSTRAINTS




# terraform_dir = Path(__file__).parent / "terraform/environments/prod"

# custom_style_fancy = Style(
#     [
#         ("qmark", "fg:#673ab7 bold"),  # token in front of the question
#         ("question", "bold"),  # question text
#         ("answer", "fg:#f44336 bold"),  # submitted answer text behind the question
#         ("pointer", "fg:#673ab7 bold"),  # pointer used in select and checkbox prompts
#         (
#             "highlighted",
#             "fg:#673ab7 bold",
#         ),  # pointed-at choice in select and checkbox prompts
#         ("selected", "fg:#cc5454"),  # style for a selected item of a checkbox
#         ("separator", "fg:#cc5454"),  # separator in lists
#         ("instruction", ""),  # user instructions for select, rawselect, checkbox
#         ("text", ""),  # plain text
#         (
#             "disabled",
#             "fg:#858585 italic",
#         ),  # disabled choices for select and checkbox prompts
#     ]
# )

# MAGENTA = "\033[95m"

# @DeprecationWarning("This feature will be ")
# def terraform_init(
#     bucket: str | None, 
#     key: str | None, 
#     region: str | None, 
#     print_stdout: bool | None
# ):
#     questionary.print(
#         "Prepare details for backend s3 storage if already not provided",
#         style="bold italic fg:ansimagenta",
#     )

#     # TERRAFORM INIT

#     if not bucket:
#         bucket = questionary.text(
#             "Enter the bucket name for the backend tfstate storage...",
#             default="abby-123",
#         ).ask()
#     if not key:
#         key = questionary.text(
#             "Enter the name of the tfstate file. Default is terraform/terraform.tfstate",
#             default="terraform/terraform.tfstate",
#         ).ask()
#     if not region:
#         region = questionary.text("Enter your aws region", default="eu-west-2").ask()

#     if print_stdout is None:
#         print_stdout = questionary.confirm(
#             "Would you like all outputs to be printed to the console?"
#         ).ask()

#     backend_config = [
#         f"-backend-config=bucket={bucket}",
#         f"-backend-config=key={key}",
#         f"-backend-config=region={region}",
#     ]

#     questionary.print(
#         "Beginning Terraform init.....", style="bold italic fg:ansimagenta"
#     )

#     with yaspin(text=f"{MAGENTA}Running terraform init", color="magenta") as sp:
#         sp.color = "magenta"
#         init_result = subprocess.run(
#             args=["terraform", "init", *backend_config],
#             cwd=terraform_dir,
#             stdout=subprocess.PIPE,
#             text=True,
#             check=True,
#         )

#     if print_stdout:
#         print(init_result.stdout)
#     else:
#         questionary.print(
#             "Terraform has been successfully initialised!",
#             style="bold italic fg:ansigreen",
#         )


# @app.command(name="setup-infra")
# def setup_terraform(
#     bucket: str | None = typer.Option(
#         None, "--bucket", help="The bucket name of the backend s3 storage"
#     ),
#     key: str | None = typer.Option(
#         "terraform/terraform.tfstate",
#         "--key",
#         help="The name of the tfstate file. Default is terraform/terraform.tfstate",
#     ),
#     region: str | None = typer.Option(
#         None, "--region", help="The aws region of the backend s3"
#     ),
#     project_name: str | None = typer.Option(
#         None,
#         "--project-name",
#         help="The name of the project. To be appended to the stream name",
#     ),
#     repo_link: str | None = typer.Option(
#         None, "--repo-link", help="The link of the repo. Defaults to the creator's repo"
#     ),
#     stream_name: str | None = typer.Option(
#         None, "--stream-name", help="The name of the kinesis stream"
#     ),
#     stream_mode: str | None = typer.Option(
#         None, "--stream-mode", help="Either PROVISIONED or ON_DEMAND"
#     ),
#     print_stdout: bool | None = typer.Option(
#         None,
#         "--print / --no-print",
#         help="True if you want the outputs to be printed else False",
#     ),
#     auto_apply: bool | None = typer.Option(
#         None,
#         "--apply / --confirm-apply",
#         help="If you want the outputs to be printed to the console",
#     ),
# ):
#     terraform_init(bucket, key, region, print_stdout)

#     # TERRAFORM PLAN
#     if not project_name:
#         project_name = questionary.text(
#             "Enter the project name. This would be appended to the stream name...",
#             default="test",
#         ).ask()
#     if not stream_name:
#         stream_name = questionary.text(
#             "Enter the name of the stream...", default="stream"
#         ).ask()
#     if not stream_mode:
#         stream_mode = questionary.select(
#             "Choose one of the stream modes available",
#             choices=[mode.value for mode in StreamMode],
#         ).ask()

#     vars = [
#         f"-var=project_name={project_name}",
#         f"-var=stream_name={stream_name}",
#         f"-var=stream_mode={stream_mode.upper()}",
#     ]

#     if repo_link:
#         vars.append(f"-var=repo_link={repo_link}")

#     questionary.print(
#         "Beginning Terraform plan.....", style="bold italic fg:ansimagenta"
#     )

#     plan_result = subprocess.run(
#         args=["terraform", "plan", *vars],
#         cwd=terraform_dir,
#         stdout=subprocess.PIPE,
#         text=True,
#         check=True,
#     )

#     if print_stdout:
#         print(plan_result.stdout)
#     else:
#         questionary.print(
#             "The stream is to be ready to be set up!",
#             style="bold italic fg:ansimagenta",
#         )

#     # TERRAFORM APPLY

#     if not auto_apply:
#         auto_apply = questionary.confirm(
#             "Are you happy to proceed with setting up the infrastructure?"
#         ).ask()
#         if not auto_apply:
#             questionary.print(
#                 "The process has been cancelled.", style="bold italic fg:ansired"
#             )

#     else:
#         questionary.print("Beginning apply....", style="bold italic fg:ansimagenta")

#         with yaspin(text=f"{MAGENTA}Running terraform plan", color="magenta") as sp:
#             apply_result = subprocess.run(
#                 args=["terraform", "apply", "--auto-approve", *vars],
#                 cwd=terraform_dir,
#                 stdout=subprocess.PIPE,
#                 text=True,
#                 check=True,
#             )
#         if print_stdout:
#             print(apply_result.stdout)
#         else:
#             questionary.print(
#                 "Your infrastructure has been set up successfully!",
#                 style="bold italic fg:ansigreen",
#             )


# @app.command(name="teardown-infra")
# def destroy_terraform(
#     bucket: str | None = typer.Option(
#         None, "--bucket", help="The bucket name of the backend s3 storage"
#     ),
#     key: str | None = typer.Option(
#         "terraform/terraform.tfstate",
#         "--key",
#         help="The name of the tfstate file. Default is terraform/terraform.tfstate",
#     ),
#     region: str | None = typer.Option(
#         None, "--region", help="The aws region of the backend s3"
#     ),
#     project_name: str | None = typer.Option(
#         None,
#         "--project-name",
#         help="The name of the project. To be appended to the stream name",
#     ),
#     repo_link: str | None = typer.Option(
#         None, "--repo-link", help="The link of the repo. Defaults to the creator's repo"
#     ),
#     stream_name: str | None = typer.Option(
#         None, "--stream-name", help="The name of the kinesis stream"
#     ),
#     stream_mode: str | None = typer.Option(
#         None, "--stream-mode", help="Either PROVISIONED or ON_DEMAND"
#     ),
#     print_stdout: bool | None = typer.Option(
#         None,
#         "--print / --no-print",
#         help="True if you want the outputs to be printed else False",
#     ),
#     destroy: bool | None = typer.Option(
#         None,
#         "--destroy / --confirm-destroy",
#         help="If you want the resources to be automatically destroyed or not",
#     ),
# ):
#     terraform_init(bucket, key, region, print_stdout)

#     if not project_name:
#         project_name = questionary.text(
#             "Enter the project name...", default="test"
#         ).ask()
#     if not stream_name:
#         stream_name = questionary.text(
#             "Enter the name of the stream...", default="stream"
#         ).ask()
#     if not stream_mode:
#         stream_mode = questionary.select(
#             "Which stream mode did you use for the stream",
#             choices=[mode.value for mode in StreamMode],
#             style=custom_style_fancy,
#         ).ask()

#     if print_stdout is None:
#         print_stdout = questionary.confirm(
#             "Would you like all outputs to be printed to the console?"
#         ).ask()

#     vars = [
#         f"-var=project_name={project_name}",
#         f"-var=stream_name={stream_name}",
#         f"-var=stream_mode={stream_mode.upper()}",
#     ]

#     if repo_link:
#         vars.append(f"-var=repo_link={repo_link}")

#     if not destroy:
#         destroy = questionary.confirm(
#             "Are you sure you want to destroy ALL infrastructure?"
#         ).ask()
#         if not destroy:
#             questionary.print("Process cancelled.", style="bold italic fg:ansired")
#             return
#     else:
#         questionary.print(
#             "Beginning teardown of resources...", style="bold italic fg:ansimagenta"
#         )

#     MAGENTA = "\033[95m"

#     with yaspin(text=f"{MAGENTA}Running terraform destroy", color="magenta") as sp:
#         result = subprocess.run(
#             args=["terraform", "destroy", "--auto-approve", *vars],
#             cwd=terraform_dir,
#             stdout=subprocess.PIPE,
#             stderr=subprocess.PIPE,
#             text=True,
#             check=True,
#         )
#     if print_stdout:
#         print(result.stdout)

#     if result.returncode == 0:
#         questionary.print(
#             "All resources have been torn down.", style="bold italic fg:ansigreen"
#         )
#     else:
#         print(result.stderr)



