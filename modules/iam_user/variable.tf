variable "iam_user_name" {
  type        = string
  description = "The name of the IAM user"
}

variable "existing_policy_arn" {
  type        = string
  default     = ""
  description = "An existing AWS Managed Policy ARN chosen from the UI dropdown"
}

variable "custom_policy_json" {
  type        = string
  default     = ""
  description = "A raw custom JSON policy string passed out of the UI text-area canvas"
}

variable "env" {}
variable "tracking_id" {}
