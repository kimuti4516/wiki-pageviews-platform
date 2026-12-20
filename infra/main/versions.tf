terraform {
  required_version = ">= 1.10"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  # state を S3 に置く（use_lockfile で同時実行を防ぐ）
  backend "s3" {
    bucket       = "wpv-tfstate-035425609903"
    key          = "main/terraform.tfstate"
    region       = "ap-northeast-1"
    encrypt      = true
    use_lockfile = true
  }
}

provider "aws" {
  region = "ap-northeast-1"
  default_tags {
    tags = {
      Project   = "wiki-pageviews-platform"
      ManagedBy = "terraform"
    }
  }
}

data "aws_caller_identity" "current" {}
