
variable "environment" {
  type    = string
  default = "prod"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
}


variable "project_name" {
  type    = string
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
}
