# DATA NEEDED

data "aws_region" "current_region" {}

data "aws_caller_identity" "my_caller_id" {}

# KINESIS

data "aws_iam_policy_document" "kinesis_policy_doc" {
  statement {
    sid    = "writestatement"
    effect = "Allow"
    principals {
      type        = "AWS"
      identifiers = [data.aws_caller_identity.my_caller_id.account_id]
    }
    actions = [
      "kinesis:DescribeStreamSummary",
      "kinesis:ListShards",
      "kinesis:PutRecord",
      "kinesis:PutRecords"
    ]
    resources = [var.kinesis_arn]
  }
}
resource "aws_kinesis_resource_policy" "kinsesis_" {
  resource_arn = var.kinesis_arn
  policy = data.aws_iam_policy_document.kinesis_policy_doc.json
}
