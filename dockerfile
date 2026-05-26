# Start with Python
FROM python:3.10-slim

# Define where the code lives INSIDE the container
WORKDIR /app

# 1. Copy ONLY the UI script
COPY app.py /app/app.py

# 2. Install Flask and Docker SDK (to talk to the host)
RUN pip install flask docker boto3 kubernetes celery redis

# 3. Expose the port for the web browser
EXPOSE 5000

# 4. Run the app
CMD ["python", "app.py"]
