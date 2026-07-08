# Production Cloud Provider Target Allocation Blueprint
provider "aws" {
  region = "us-east-1"
}

resource "aws_instance" "smart_grid_server" {
  ami           = "ami-0c55b159cbfafe1f0" # Ubuntu Server Target
  instance_type = "t3.medium"

  tags = {
    Name = "SmartGrid-MLOps-Production-Node"
  }
}