import os
import uuid
import boto3
import subprocess
from flask import Flask, render_template_string, request, jsonify
from celery import Celery

app = Flask(__name__)

# Initialize Celery to communicate through our internal Kubernetes Redis broker service
REDIS_URL = os.environ.get('REDIS_URL', 'redis://redis-service:6379/0')
celery_app = Celery('tasks', broker=REDIS_URL, backend=REDIS_URL)

# Optional configuration to fine-tune celery behavior for long-running IAC jobs
celery_app.conf.update(
    task_track_started=True,
    task_result_expires=1800, # Clean task metadata from Redis after 30 minutes
)

def get_aws_account_id(access_key, secret_key):
    """Fetches the unique AWS Account ID to isolate S3 remote state paths."""
    try:
        sts_client = boto3.client(
            'sts',
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key
        )
        identity = sts_client.get_caller_identity()
        return identity['Account']
    except Exception as e:
        raise Exception(f"Failed to authenticate with provided keys: {str(e)}")

# Preserving your exact HTML layout code completely intact
HTML_FORM = '''
<!DOCTYPE html>
<html>
<head>
    <title>SRE Orchestration Portal</title>
    <style>
        :root { --primary: #6366f1; --dark: #0f172a; --card: #1e293b; --text: #f8fafc; --danger: #ef4444; }
        body { font-family: 'Inter', sans-serif; background-color: var(--dark); color: var(--text); margin: 0; padding: 40px; }
        .container { max-width: 900px; margin: auto; }
        .card-container { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-top: 20px; }
        .service-card { background: var(--card); border: 2px solid transparent; border-radius: 12px; padding: 20px; text-align: center; cursor: pointer; transition: 0.3s; }
        .service-card:hover { border-color: #334155; }
        .service-card.selected { border-color: var(--primary); background: #1e293b; box-shadow: 0 0 20px rgba(99, 102, 241, 0.2); }
        .service-card i { font-size: 28px; display: block; margin-bottom: 10px; }
        .form-section { background: var(--card); padding: 30px; border-radius: 12px; margin-top: 30px; display: none; }
        label { display: block; margin-bottom: 8px; font-weight: 500; color: #cbd5e1; }
        input, select, textarea { width: 100%; padding: 12px; background: #0f172a; border: 1px solid #334155; border-radius: 8px; color: white; margin-bottom: 20px; font-family: inherit; box-sizing: border-box; }
        textarea { font-family: monospace; resize: vertical; color: #a7f3d0; background: #020617; border-color: #1e293b; }
        .toggle-group { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; background: #111827; padding: 12px; border-radius: 8px; border: 1px solid #1e293b; }
        .toggle-group input[type="checkbox"] { width: auto; margin-bottom: 0; cursor: pointer; transform: scale(1.2); }
        .toggle-group span { font-weight: 500; color: #f1f5f9; cursor: pointer; }
        .conditional-field { display: none; margin-left: 10px; border-left: 3px solid var(--primary); padding-left: 15px; }
        .btn-group { display: flex; justify-content: flex-end; gap: 15px; margin-top: 30px; }
        .btn { padding: 12px 30px; border-radius: 8px; font-weight: 600; cursor: pointer; border: none; transition: 0.2s; }
        .btn-next { background: var(--primary); color: white; }
        .btn-destroy { background: var(--danger); color: white; }
        .btn-back { background: transparent; color: #94a3b8; }
        .btn:hover { opacity: 0.9; }
    </style>
</head>
<body>
    <div class="container">
        <h1>SRE Orchestration Portal</h1>
        <form method="POST" action="/manage" id="mainForm">
            <input type="hidden" name="service_type" id="service_type" value="">
            
            <div id="serviceSelection">
                <h3>1. Select a Service Module</h3>
                <div class="card-container">
                    <div class="service-card" onclick="selectService('ec2')">
                        <i>💻</i><strong>EC2 Instance</strong>
                    </div>
                    <div class="service-card" onclick="selectService('s3')">
                        <i>☁️</i><strong>S3 Bucket</strong>
                    </div>
                    <div class="service-card" onclick="selectService('rds')">
                        <i>📊</i><strong>RDS Database</strong>
                    </div>
                    <div class="service-card" onclick="selectService('iam_user')">
                        <i>👤</i><strong>IAM User</strong>
                    </div>
                </div>
            </div>

            <div id="credentials_section" class="form-section" style="display:block; margin-top:20px;">
                <h3>2. Target AWS Account Identity</h3>
                <label>AWS Access Key ID</label>
                <input type="text" name="aws_access_key" required placeholder="AKIAIOSFODNN7EXAMPLE">
                <label>AWS Secret Access Key</label>
                <input type="password" name="aws_secret_key" required placeholder="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY">
            </div>

            <div id="ec2_config" class="form-section">
                <h3>Configure EC2 Details</h3>
                <label>AMI ID</label>
                <input type="text" name="ec2_ami" placeholder="ami-02166c47d457c16a3">
                <label>Instance Type</label>
                <input type="text" name="ec2_type" value="t3.micro">
                <label>Region</label>
                <input type="text" name="region" value="us-east-1">
            </div>

            <div id="s3_config" class="form-section">
                <h3>Configure S3 Details</h3>
                <label>Bucket Name</label>
                <input type="text" name="s3_name" placeholder="my-unique-bucket-name">
                <label>Versioning</label>
                <select name="s3_versioning">
                    <option value="Enabled">Enabled</option>
                    <option value="Suspended">Suspended</option>
                </select>
                <label>Region</label>
                <input type="text" name="region" value="us-east-1">
            </div>

            <div id="rds_config" class="form-section">
                <h3>Configure RDS Details</h3>
                <label>DB Instance Identifier</label>
                <input type="text" name="rds_id" placeholder="my-db-instance">
                <label>Engine</label>
                <select name="rds_engine">
                    <option value="postgres">PostgreSQL</option>
                    <option value="mysql">MySQL</option>
                </select>
                <label>Region</label>
                <input type="text" name="region" value="us-east-1">
            </div>

            <div id="iam_user_config" class="form-section">
                <h3>Configure IAM Identity & Permissions</h3>
                <label>Requested IAM Username</label>
                <input type="text" name="iam_username" placeholder="e.g., pipeline-runner">
                
                <div class="toggle-group">
                    <input type="checkbox" id="toggleExistingCheck" onchange="togglePolicyFields()">
                    <span>Attach an Existing AWS Managed Policy (String ARN)</span>
                </div>
                
                <div id="existingPolicyFieldBlock" class="conditional-field">
                    <label>Select AWS Managed Policy ARN</label>
                    <select id="existingPolicySelect" name="existing_policy_arn">
                        <option value="">-- None Selected --</option>
                        <option value="arn:aws:iam::aws:policy/AdministratorAccess">AdministratorAccess</option>
                        <option value="arn:aws:iam::aws:policy/AmazonS3FullAccess">AmazonS3FullAccess</option>
                        <option value="arn:aws:iam::aws:policy/AmazonEC2ReadOnlyAccess">AmazonEC2ReadOnlyAccess</option>
                        <option value="arn:aws:iam::aws:policy/CloudWatchFullAccess">CloudWatchFullAccess</option>
                    </select>
                </div>

                <div class="toggle-group">
                    <input type="checkbox" id="toggleCustomCheck" onchange="togglePolicyFields()">
                    <span>Attach Custom Inline Policy (JSON Document Template)</span>
                </div>

                <div id="customPolicyFieldBlock" class="conditional-field">
                    <label style="color: #818cf8;">💡 Quick-Load Custom JSON Template</label>
                    <select id="jsonTemplatePicker" onchange="applyJsonTemplate()">
                        <option value="empty">-- Empty Blank Policy --</option>
                        <option value="s3_read">S3 Read-Only Template</option>
                        <option value="ec2_reboot">EC2 Instance Rebooter Template</option>
                        <option value="secrets_read">Secrets Manager Reader Template</option>
                    </select>

                    <label>Custom Inline JSON Policy Document</label>
                    <textarea id="customPolicyTextarea" name="custom_policy_json" rows="10" placeholder="Select a template above or modify raw JSON here..."></textarea>
                </div>
                
                <label>Region (Global Context Endpoint)</label>
                <input type="text" name="region" value="us-east-1">
            </div>

            <div id="common_config" class="form-section">
                 <h3>3. Runtime Execution Parameters</h3>
                 <label>Stack Tracking Label Name</label>
                 <input type="text" name="stack_name" required placeholder="e.g., deployment-user-stack">
                 <label>Environment Context</label>
                 <select name="env">
                    <option value="dev">Development</option>
                    <option value="staging">Staging</option>
                    <option value="prod">Production</option>
                </select>
                <div class="btn-group">
                    <button type="button" class="btn btn-back" onclick="location.reload()">Reset Portal</button>
                    <button type="submit" name="action" value="apply" class="btn btn-next">Apply (Deploy)</button>
                    <button type="submit" name="action" value="destroy" class="btn btn-destroy" onclick="return confirm('Destroy this resource stack?')">Destroy (Cleanup)</button>
                </div>
            </div>
        </form>
    </div>

    <script>
        const templates = {
            empty: "",
            s3_read: JSON.stringify({
                "Version": "2012-10-17",
                "Statement": [{ "Effect": "Allow", "Action": ["s3:GetObject", "s3:ListBucket"], "Resource": "*" }]
            }, null, 2),
            ec2_reboot: JSON.stringify({
                "Version": "2012-10-17",
                "Statement": [{ "Effect": "Allow", "Action": ["ec2:DescribeInstances", "ec2:RebootInstances"], "Resource": "*" }]
            }, null, 2),
            secrets_read: JSON.stringify({
                "Version": "2012-10-17",
                "Statement": [{ "Effect": "Allow", "Action": ["secretsmanager:GetSecretValue"], "Resource": "*" }]
            }, null, 2)
        };

        function applyJsonTemplate() {
            const picker = document.getElementById('jsonTemplatePicker');
            const textarea = document.getElementById('customPolicyTextarea');
            textarea.value = templates[picker.value];
        }

        function togglePolicyFields() {
            const existingCheck = document.getElementById('toggleExistingCheck');
            const existingBlock = document.getElementById('existingPolicyFieldBlock');
            const existingSelect = document.getElementById('existingPolicySelect');

            const customCheck = document.getElementById('toggleCustomCheck');
            const customBlock = document.getElementById('customPolicyFieldBlock');
            const customTextarea = document.getElementById('customPolicyTextarea');
            const templatePicker = document.getElementById('jsonTemplatePicker');

            if (existingCheck.checked) {
                existingBlock.style.display = "block";
            } else {
                existingBlock.style.display = "none";
                existingSelect.value = ""; 
            }

            if (customCheck.checked) {
                customBlock.style.display = "block";
                if(customTextarea.value === "") {
                     customTextarea.value = templates['empty'];
                     templatePicker.value = "empty";
                }
            } else {
                customBlock.style.display = "none";
                customTextarea.value = ""; 
                templatePicker.value = "empty";
            }
        }

        function selectService(type) {
            document.querySelectorAll('.service-card').forEach(c => c.classList.remove('selected'));
            event.currentTarget.classList.add('selected');
            document.getElementById('service_type').value = type;
            document.getElementById('common_config').style.display = 'block';
            document.querySelectorAll('.form-section').forEach(s => {
                if(s.id === type + '_config' || s.id === 'common_config' || s.id === 'credentials_section') s.style.display = 'block';
                else if(s.id !== 'credentials_section' && s.id !== 'common_config') s.style.display = 'none';
            });
        }
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML_FORM)

@app.route('/manage', methods=['POST'])
def manage():
    service = request.form.get('service_type')
    action = request.form.get('action') 
    env = request.form.get('env')
    region = request.form.get('region')
    
    access_key = request.form.get('aws_access_key', '').strip()
    secret_key = request.form.get('aws_secret_key', '').strip()
    user_stack_input = request.form.get('stack_name', '').strip().replace(' ', '-').lower()

    if not access_key or not secret_key or not user_stack_input or not service:
        return "<h3>Validation Error:</h3><p>Service Selection, AWS Credentials, and Tracking Label are mandatory.</p>"

    try:
        account_id = get_aws_account_id(access_key, secret_key)
    except Exception as e:
        return f"<h3>Authentication Failure:</h3><p>{str(e)}</p>"

    if action == "apply":
        unique_suffix = uuid.uuid4().hex[:6]
        job_id = f"{user_stack_input}-{unique_suffix}"
    else:
        job_id = user_stack_input

    # Bundle the runtime tracking contexts into serializable data types for Redis
    task_payload = {
        "service": service,
        "action": action,
        "env": env,
        "region": region,
        "access_key": access_key,
        "secret_key": secret_key,
        "job_id": job_id,
        "account_id": account_id,
        "extra_vars": {}
    }

    if service == 'ec2':
        task_payload["extra_vars"]["TF_VAR_ami_id"] = request.form.get('ec2_ami', '')
        task_payload["extra_vars"]["TF_VAR_instance_type"] = request.form.get('ec2_type', '')
    elif service == 's3':
        task_payload["extra_vars"]["TF_VAR_bucket_name"] = request.form.get('s3_name', '')
        task_payload["extra_vars"]["TF_VAR_versioning"] = request.form.get('s3_versioning', '')
    elif service == 'rds':
        task_payload["extra_vars"]["TF_VAR_db_id"] = request.form.get('rds_id', '')
        task_payload["extra_vars"]["TF_VAR_engine"] = request.form.get('rds_engine', '')
    elif service == 'iam_user':
        task_payload["extra_vars"]["TF_VAR_iam_user_name"] = request.form.get('iam_username', '')
        task_payload["extra_vars"]["TF_VAR_existing_policy_arn"] = request.form.get('existing_policy_arn', '')
        task_payload["extra_vars"]["TF_VAR_custom_policy_json"] = request.form.get('custom_policy_json', '').strip()

    try:
        # HIGH CONCURRENCY EFFICIENCY: Offload request payload to Redis queue instantly (<5ms)
        task_result = run_terragrunt_pipeline.delay(task_payload)

        return f'''
        <div style="font-family:sans-serif; background:#0f172a; color:#fff; padding:30px; border-radius:12px; max-width:600px; margin:40px auto;">
            <h3 style="color:#22c55e;">✓ Pipeline Task Dispatched into Queue</h3>
            <p>Target AWS Account ID Context: <b style="color:#eab308;">{account_id}</b></p>
            <p>Your asynchronous queue task ID is: <b style="background:#1e293b; padding:4px 8px; color:#6366f1; border-radius:4px; font-family:monospace; font-size:16px;">{task_result.id}</b></p>
            <br>
            <a href="/logs/{task_result.id}" style="color:#6366f1; text-decoration:none; font-weight:bold;">→ Monitor Scaled Execution Stream Logs</a>
        </div>
        '''
            
    except Exception as e:
        return f"<h3>Queue Orchestration Error:</h3><p>{str(e)}</p>"


@celery_app.task(bind=True, name='tasks.run_terragrunt_pipeline')
def run_terragrunt_pipeline(self, payload):
    """Asynchronous worker method running inside the warm persistent background container."""
    service = payload["service"]
    action = payload["action"]
    job_id = payload["job_id"]
    env = payload["env"]
    region = payload["region"]
    account_id = payload["account_id"]

    # Assemble operating environment context variables for Terragrunt process
    full_env = os.environ.copy()
    full_env.update({
        "AWS_ACCESS_KEY_ID": payload["access_key"],
        "AWS_SECRET_ACCESS_KEY": payload["secret_key"],
        "AWS_DEFAULT_REGION": region,
        "TF_VAR_env": env,
        "TF_VAR_region": region,
        "TF_VAR_provider": "aws",
        "TF_VAR_tracking_id": job_id,
        "TF_VAR_aws_account_id": account_id
    })
    
    # Inject service-specific parameters
    full_env.update(payload["extra_vars"])

    base_folder = f"aws/{service}"
    isolated_parent_dir = f"runs/{job_id}/aws"
    isolated_run_path = f"{isolated_parent_dir}/{service}"

    command_to_run = (
        f"mkdir -p /infra/{isolated_run_path} && "
        f"cp /infra/aws/terragrunt.hcl /infra/{isolated_parent_dir}/terragrunt.hcl && "
        f"cp -r /infra/{base_folder}/* /infra/{isolated_run_path}/ && "
        f"cd /infra/{isolated_run_path} && "
        f"/usr/local/bin/terragrunt {action} --terragrunt-non-interactive -auto-approve && "
        f"rm -rf /infra/runs/{job_id}"
    )

    # Launch subprocess directly and update current logging strings sequentially into Redis
    process = subprocess.Popen(
        ["/bin/bash", "-c", command_to_run],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=full_env
    )

    log_buffer = "Worker pulled task from Redis queue. Initializing Terragrunt runtime operations...\n"
    for line in process.stdout:
        log_buffer += line
        # Live-stream progress states directly into Redis buffer strings
        self.update_state(state='PROGRESS', meta={'logs': log_buffer})

    process.wait()

    if process.returncode == 0:
        return {'logs': log_buffer + "\n--- INFRASTRUCTURE PIPELINE SUCCESSFUL ---", 'status': 'SUCCESS'}
    else:
        return {'logs': log_buffer + f"\n--- PIPELINE FAILED WITH EXIT CODE {process.returncode} ---", 'status': 'FAILED'}


@app.route('/logs/<task_id>')
def stream_logs(task_id):
    task = run_terragrunt_pipeline.AsyncResult(task_id)
    
    if task.state == 'PENDING':
        out = "Task is sitting in Redis queue. Waiting for an available worker pod..."
        refresh_rate = "2"
    elif task.state == 'STARTED':
        out = "Worker accepted task. Bootstrapping isolated run directories..."
        refresh_rate = "2"
    elif task.state == 'PROGRESS':
        out = task.info.get('logs', 'Reading operational log sequences...')
        refresh_rate = "4"
    elif task.state == 'SUCCESS':
        out = task.result.get('logs', 'Execution completed.')
        refresh_rate = "30"  # Reduce browser refresh load since execution finished
    elif task.state == 'FAILURE':
        out = f"Pipeline Runner Interrupted. Stack Failure Trace: {str(task.info)}"
        refresh_rate = "30"
    else:
        out = f"Current Pipeline State Tracking status: {task.state}"
        refresh_rate = "5"

    return f'<html><head><meta http-equiv="refresh" content="{refresh_rate}"></head><body style="background:#1e1e1e;color:#d4d4d4;padding:20px;"><pre>{out}</pre></body></html>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
