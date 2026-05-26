variable "db_id" {}
variable "engine" {}
variable "region" {}
variable "env" {}

provider "aws" {
  region = var.region
}

resource "aws_db_instance" "default" {
  allocated_storage   = 10
  db_name             = "mydb_${var.env}"
  identifier          = "${var.db_id}-${var.env}"
  engine              = var.engine
  engine_version      = var.engine == "postgres" ? "15.4" : "8.0"
  instance_class      = "db.t3.micro"
  username            = "adminuser"
  password            = "SecurePassword123" 
  skip_final_snapshot = true

  tags = {
    Environment = var.env
  }
}
