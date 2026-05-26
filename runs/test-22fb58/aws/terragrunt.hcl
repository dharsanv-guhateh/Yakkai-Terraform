remote_state {
  backend = "s3"
  
  generate = {
    path      = "backend.tf"
    if_exists = "overwrite_terragrunt"
  }

  config = {
    # Dynamically separates root paths by AWS Account ID first
    bucket  = "sre-portal-tfstate-dharsanv"  
    key     = "account-${get_env("TF_VAR_aws_account_id")}/${get_env("TF_VAR_env")}/${path_relative_to_include()}/${get_env("TF_VAR_tracking_id")}/terraform.tfstate"
    region  = get_env("TF_VAR_region")
    encrypt = true
  }
}
