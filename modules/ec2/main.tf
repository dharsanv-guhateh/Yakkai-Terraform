variable "ami_id" {}
variable "instance_type" {}
variable "region" {}
variable "env" {}

provider "aws" {
  region = var.region
}

resource "aws_instance" "app_server" {
  ami           = var.ami_id
  instance_type = var.instance_type

  tags = {
    Name        = "cloud-ui-server-${var.env}"
    Environment = var.env
  }
}
