# PROD

# Backend

terraform {
  backend "s3" {}
}

# Provider

provider "aws" {
  region = "eu-west-2"
  default_tags {
    tags = {
      Environment = var.environment
      Project     = var.project_name
      Management  = "Terraform Managed"
      Repo        = var.repo_link
    }
  }
}


module "kinesis" {
  source       = "../../modules/kinesis"
  project_name = var.project_name
  stream_name  = var.stream_name
  stream_mode  = var.stream_mode
  environment  = var.environment
}


module "iam" {
  source      = "../../modules/iam"
  kinesis_arn = module.kinesis.kinesis_arn
}


