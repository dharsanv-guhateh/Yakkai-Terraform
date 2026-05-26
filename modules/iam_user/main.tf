resource "aws_iam_user" "new_user" {
  name = var.iam_user_name
  tags = {
    Environment = var.env
    JobID       = var.tracking_id
    ManagedBy   = "SRE-Portal"
  }
}

# Attachment 1: Attaches standard policy string ARNs if enabled/selected in UI
resource "aws_iam_user_policy_attachment" "managed_attach" {
  count      = var.existing_policy_arn != "" ? 1 : 0
  user       = aws_iam_user.new_user.name
  policy_arn = var.existing_policy_arn
}

# Attachment 2: Evaluates custom JSON template structures safely 
resource "aws_iam_user_policy" "custom_inline" {
  count  = var.custom_policy_json != "" ? 1 : 0
  name   = "${var.iam_user_name}-custom-policy"
  user   = aws_iam_user.new_user.name
  policy = var.custom_policy_json
}
