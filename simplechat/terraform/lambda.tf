# ------------------------------------------------------------
# Aplicación: AWS Lambda (lambda/index.py)
# ------------------------------------------------------------
locals {
  chat_function_name = "${var.project_name}-chat"
}

# Secreto que ya existe en AWS Secrets Manager.
# Terraform consulta sus metadatos y su ARN, no el valor de la clave.
data "aws_secretsmanager_secret" "gemini_api_key" {
  name = "simplechat/gemini-api-key"
}

# Identidad que Lambda asume cuando se ejecuta
data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "chat_lambda" {
  name               = "${var.project_name}-chat-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

# Permiso para que Lambda escriba sus registros en CloudWatch Logs
resource "aws_iam_role_policy_attachment" "chat_lambda_basic" {
  role       = aws_iam_role.chat_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# La Lambda solo puede leer el secreto de Gemini indicado arriba
data "aws_iam_policy_document" "chat_lambda_gemini_secret" {
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [data.aws_secretsmanager_secret.gemini_api_key.arn]
  }
}

resource "aws_iam_role_policy" "chat_lambda_gemini_secret" {
  name   = "gemini-api-key-read"
  role   = aws_iam_role.chat_lambda.id
  policy = data.aws_iam_policy_document.chat_lambda_gemini_secret.json
}

# Log group gestionado por Terraform, con retención limitada
resource "aws_cloudwatch_log_group" "chat_lambda" {
  name              = "/aws/lambda/${local.chat_function_name}"
  retention_in_days = var.log_retention_days
}

# Empaqueta el directorio lambda/ como un ZIP
data "archive_file" "chat_lambda" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda"
  output_path = "${path.module}/.build/chat_lambda.zip"
  excludes    = ["__pycache__"]
}

resource "aws_lambda_function" "chat" {
  function_name = local.chat_function_name
  role          = aws_iam_role.chat_lambda.arn

  runtime     = "python3.14"
  handler     = "index.lambda_handler"
  timeout     = var.lambda_timeout_seconds
  memory_size = 128

  filename         = data.archive_file.chat_lambda.output_path
  source_code_hash = data.archive_file.chat_lambda.output_base64sha256

  environment {
    variables = {
      MODEL_ID                  = var.model_id
      GEMINI_API_KEY_SECRET_ARN = data.aws_secretsmanager_secret.gemini_api_key.arn
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.chat_lambda_basic,
    aws_iam_role_policy.chat_lambda_gemini_secret,
    aws_cloudwatch_log_group.chat_lambda,
  ]
}