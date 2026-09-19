terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = { source = "hashicorp/aws", version = ">= 5.0" }
  }
}

variable "region" { default = "us-east-1" }
variable "project" { default = "vibesearch" }

provider "aws" { region = var.region }

# Minimal starter: S3 bucket for screenshots/artifacts + notes for RDS/ElastiCache.
resource "aws_s3_bucket" "artifacts" {
  bucket = "${var.project}-artifacts"
}

output "artifacts_bucket" { value = aws_s3_bucket.artifacts.bucket }
