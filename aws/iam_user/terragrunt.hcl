include "root" {
  path = find_in_parent_folders()
}

terraform {
  source = "/usr/src/modules//iam_user"
}

inputs = {
  env                 = get_env("TF_VAR_env")
  tracking_id         = get_env("TF_VAR_tracking_id")
  iam_user_name       = get_env("TF_VAR_iam_user_name")
  existing_policy_arn = get_env("TF_VAR_existing_policy_arn")
  custom_policy_json  = get_env("TF_VAR_custom_policy_json")
}
