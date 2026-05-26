# Automatically inherits the remote_state configuration from the root file
include "root" {
  path = find_in_parent_folders()
}

terraform {
  source = "/usr/src/modules/rds"
}

inputs = {
  env    = get_env("TF_VAR_env")
  region = get_env("TF_VAR_region")
  db_id  = get_env("TF_VAR_db_id")
  engine = get_env("TF_VAR_engine")
}
