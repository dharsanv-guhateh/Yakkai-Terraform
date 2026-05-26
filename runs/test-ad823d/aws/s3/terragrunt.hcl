# Automatically inherits the remote_state configuration from the root file
include "root" {
  path = find_in_parent_folders()
}

terraform {
  source = "/usr/src/modules/s3"
}

inputs = {
  env         = get_env("TF_VAR_env")
  region      = get_env("TF_VAR_region")
  bucket_name = get_env("TF_VAR_bucket_name")
  versioning  = get_env("TF_VAR_versioning")
}
