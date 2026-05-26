# Automatically inherits the remote_state configuration from the root file
include "root" {
  path = find_in_parent_folders()
}

terraform {
  source = "/usr/src/modules//ec2"
}

# Dynamically pull values directly from the UI inputs
inputs = {
  env           = get_env("TF_VAR_env")
  region        = get_env("TF_VAR_region")
  ami_id        = get_env("TF_VAR_ami_id")
  instance_type = get_env("TF_VAR_instance_type")
  tracking_id   = get_env("TF_VAR_tracking_id")
  
  # NEW: Pass the unique tracking ID as the name variable for the EC2 instance
  instance_name = "ec2-${get_env("TF_VAR_tracking_id")}"
}
