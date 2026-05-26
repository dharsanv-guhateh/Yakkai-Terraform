variable "ami_id" {}
variable "instance_type" {}
variable "region" {}

provider "aws" {
  region = var.region
}

resource "aws_instance" "web_server" {
  ami           = var.ami_id
  instance_type = var.instance_type


  tags = {
    Name        = var.instance_name # <-- This makes the name unique in AWS Console
    Environment = var.env
    ManagedBy   = "SRE-Portal"
    JobID       = var.tracking_id
  }
}
