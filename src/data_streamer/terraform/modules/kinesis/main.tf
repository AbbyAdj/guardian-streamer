
resource "aws_kinesis_stream" "data_stream" {
  name             = "${var.project_name}-${var.stream_name}"
  shard_count      = var.stream_mode == "PROVISIONED" ? var.shard_count : null
  retention_period = var.retention_period
  shard_level_metrics = [
    "IncomingBytes",
    "OutgoingBytes",
    "IncomingRecords",
    "OutgoingRecords"
  ]

  stream_mode_details {
    stream_mode = var.stream_mode
  }

  tags = {
    environment = var.environment
  }
}