variable "project_name" {
    type = string
}   


variable "stream_name" {
    type = string
}

variable "shard_count" {
    type = number
    default = 1
}

variable "retention_period" {
    type = number
    default = 72
}

variable "stream_mode" {
    type = string
    default = "ON_DEMAND"
}

variable "environment" {
    type = string
}