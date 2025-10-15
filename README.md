# Guardian Streamer

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](#license)

**Guardian Streamer** is a Python-based data streaming and processing project designed to make real-time data ingestion, transformation, and output distribution seamless and modular. It enables users to pull data from the guardian API and push it to a AWS Kinesis stream.

---

## Table of Contents

1. [Features](#features)  
2. [Getting Started](#getting-started)  
   - [Prerequisites](#prerequisites)  
   - [Installation](#installation)   
   - [Running](#running)  
3. [Usage & Examples](#usage--examples)  
4. [Testing](#testing)  
5. [License](#license)  
6. [Acknowledgements](#acknowledgements)

---

## Features

- Data ingestion from the Guardian API.
- Ability to push data to any Kinesis stream.
- A CLI implementation with defined commands;
- Robust error handling and logging.
- Easily configurable and extendable architecture  

---

## Getting Started

### Prerequisites

- Python 3.12 or later  
- `pip` and `make`  
- AWS CLI (To be able to use the tool effectively as it connects to AWS)
- Optional: Terraform CLI (To setup a Kinesis stream if one hasn't been setup already)  

---

### Installation

Clone the repository:


```bash
git clone https://github.com/AbbyAdj/guardian-streamer.git
cd guardian-streamer
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate 
```

Install dependencies:

```bash
pip install -r requirements.txt -r requirements-dev.txt

# or if make is installed

make requirements
```

(Note that the build has been added to this project. If you prefer to re-build, run the following command)
```bash
# assuming build has already been installed, if not run the command below
# You can edit the metadata in pyproject.toml if you would prefer to have it packaged with your details:

pip install build

# then:

python -m build
pip install dist/data_streaming_project-1.0.0-py3-none-any.whl
pip install dist/data_streaming_project-1.0.0-tar.gz

# Note that the file name might be different if it is a different version from 1.0.0

```

---

### Running

If the stream has not been set up, the program will not run. You can do so with terraform as all resources have been setup for you. 
Follow the instructions below

```bash
cd src/data_streamer/terraform/environments/prod

# Fill in the prod.hcl file with the relevant details it is asking for, for the remote s3 backend storage for the tfstate.


terraform init -backend-config=prod.hcl

terraform plan -var=project_name={project_name} -var=stream_name={stream_name} -var=stream_mode={stream_mode(ON_DEMAND | PROVISIONED)}

terraform apply -var=project_name={project_name} -var=stream_name={stream_name} -var=stream_mode={stream_mode(ON_DEMAND | PROVISIONED)}

```

To start the streamer:


```bash
# Create a .env file and input the key value pair GUARDIAN_API_KEY

# If running the script, add the block in the examples section below to the main.py file

python src.data_streamer.main

# If you installed the .whl or .tar.gz file, run the example command below

data_streamer -s "food and culture in London" -b "guardian_content" -p "test_key" -d "2025-01-01"

# OR

data_streamer --search-term "food and culture in London" --broker-ref "guardian_content" --partition-key "test_key" --date-from "2025-01-01"

```

---

## Usage & Examples

**Example: Publish Data to Kinesis**

```python
from data_streamer.main import message_publisher

if __name__ == "__main__":
    result = message_publisher(
        search_term = "food and culture in London",
        message_broker_ref = "guardian_content",
        partition_key = "test_key",
        date_from = "2025-01-01"
    )
    print(result)
```

---

## Testing

Run the test suite:

```bash
pytest

# OR

make run-pytest
```

With coverage report:

```bash
coverage run

# OR

make check-coverage
```

---

---

## Contributing

Contributions are welcome!  

1. Fork the repo  
2. Create your feature branch:  
   ```bash
   git checkout -b feature/your-feature
   ```
3. Commit your changes:  
   ```bash
   git commit -m "Add feature X"
   ```
4. Push to branch and open a pull request  

Please ensure your code passes tests and follows [PEP8](https://peps.python.org/pep-0008/) style guidelines.

---

## License

This project is licensed under the **MIT License**.  
See the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

- Built with ❤️ using Python.
- Inspired by my ever growing love for coding.
- Thanks to all open-source contributors.

---
