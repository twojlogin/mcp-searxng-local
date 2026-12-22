FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir .

# Default points to host machine; override when running the container.
ENV SEARXNG_URL=http://host.docker.internal:8888

ENTRYPOINT ["mcp-searxng-local"]
