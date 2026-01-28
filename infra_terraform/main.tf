provider "aws" {
  region = "us-east-1"
}

# -------------------------
# Random suffix for S3
# -------------------------
resource "random_id" "suffix" {
  byte_length = 4
}

# -------------------------
# S3 Bronze Bucket
# -------------------------
resource "aws_s3_bucket" "bronze" {
  bucket = "genai-bronze-${random_id.suffix.hex}"
}

# -------------------------
# Kinesis Stream
# -------------------------
resource "aws_kinesis_stream" "logs" {
  name             = "genai-llm-logs"
  shard_count      = 1
  retention_period = 24
}

# -------------------------
# IAM Role for Lambda
# -------------------------
resource "aws_iam_role" "lambda_role" {
  name = "genai-kinesis-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Effect    = "Allow",
      Principal = { Service = "lambda.amazonaws.com" },
      Action    = "sts:AssumeRole"
    }]
  })
}

# -------------------------
# IAM Policy for Lambda
# -------------------------
resource "aws_iam_role_policy" "lambda_policy" {
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect = "Allow",
        Action = [
          "s3:PutObject"
        ],
        Resource = "${aws_s3_bucket.bronze.arn}/*"
      },
      {
        Effect = "Allow",
        Action = [
          "kinesis:GetRecords",
          "kinesis:GetShardIterator",
          "kinesis:DescribeStream",
          "kinesis:ListStreams"
        ],
        Resource = aws_kinesis_stream.logs.arn
      },
      {
        Effect = "Allow",
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ],
        Resource = "*"
      }
    ]
  })
}

# -------------------------
# Lambda Function
# -------------------------
resource "aws_lambda_function" "bronze_writer" {
  function_name = "genai-bronze-writer"
  role          = aws_iam_role.lambda_role.arn
  handler       = "handler.lambda_handler"
  runtime       = "python3.10"
  filename = "../src/lambda_ingestion/lambda.zip"
  timeout       = 30
}

# -------------------------
# Kinesis → Lambda Trigger
# -------------------------
resource "aws_lambda_event_source_mapping" "kinesis_to_lambda" {
  event_source_arn  = aws_kinesis_stream.logs.arn
  function_name     = aws_lambda_function.bronze_writer.arn
  starting_position = "LATEST"
}
