
variable "environment" {
  type    = string
  default = "dev"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "eu-west-2"
}


variable "project_name" {
  type    = string
  default = "data-streamer-project"
}

variable "repo_link" {
  type    = string
  default = "https://github.com/AbbyAdj/guardian-streamer"
}

variable "stream_name" {
  type = string
}

variable "stream_mode" {
  type = string
  default = "ON_DEMAND"
}
