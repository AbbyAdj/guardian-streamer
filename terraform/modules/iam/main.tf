# DATA NEEDED

data "aws_region" "curent_region" {}

data "aws_caller_identity" "my_caller_id" {}

# KINESIS

resource "aws_kinesis_resource_policy" "kinsesis_" {
  resource_arn = var.kinesis_arn

  policy = <<EOF
{
  "Version": "2012-10-17",
  "Id": "writePolicy",
  "Statement": [{
    "Sid": "writestatement",
    "Effect": "Allow",
    "Principal": {
      "AWS": "123456789456"
    },
    "Action": [
      "kinesis:CreateStream",
      "kinesis:DeleteStream",
      "kinesis:DecreaseStreamRetentionPeriod",
      "kinesis:IncreaseStreamRetentionPeriod",
      "kinesis:DescribeStreamSummary",
      "kinesis:ListShards",
      "kinesis:PutRecord",
      "kinesis:PutRecords"
    ],
    "Resource": "${var.kinesis_arn}"
  }]
}
EOF
}
