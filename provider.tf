terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
      version = "6.10.0"
    }
  }
   backend "s3" {
    bucket = "my-tf-s3.backend"
    key    = "StaticSite"
    region = "ap-south-1"
  }
}

provider "aws" {
  region = var.region
}