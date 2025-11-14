FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim
WORKDIR /app

# All environment variables in one layer
ENV UV_SYSTEM_PYTHON=1 \
    UV_COMPILE_BYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DOCKER_CONTAINER=1 \
    AWS_REGION=${AWS_DEFAULT_REGION:-us-west-2} \
    AWS_DEFAULT_REGION=${AWS_DEFAULT_REGION:-us-west-2} \
    AWS_PROFILE=${AWS_PROFILE:-clarivate-lscs-scratch} \
    FLASK_HOST=${FLASK_HOST:-0.0.0.0} \
    FLASK_PORT=${FLASK_PORT:-8000} \
    FLASK_DEBUG=${FLASK_DEBUG:-true} \
    UPLOAD_FOLDER=${UPLOAD_FOLDER:-uploads} \
    MAX_FILE_SIZE_MB=${MAX_FILE_SIZE_MB:-5} \
    SERPAPI_KEY=${SERPAPI_KEY} \
    BEDROCK_IMAGE_REGION=${BEDROCK_IMAGE_REGION:-us-west-2} \
    BEDROCK_VIDEO_REGION=${BEDROCK_VIDEO_REGION:-us-east-1}



COPY requirements.txt requirements.txt
# Install from requirements file
RUN uv pip install -r requirements.txt




RUN uv pip install aws-opentelemetry-distro>=0.10.1


# Set AWS region environment variable

# Signal that this is running in Docker for host binding logic
ENV DOCKER_CONTAINER=1

# Create non-root user
RUN useradd -m -u 1000 bedrock_agentcore
USER bedrock_agentcore

EXPOSE 8080
EXPOSE 8000

# Copy entire project (respecting .dockerignore)
COPY . .

# Use the full module path

CMD ["opentelemetry-instrument", "python", "-m", "api"]
