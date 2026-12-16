# Linux image that already has Python 3.12 and uv installed
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /code

# Put the virtual environment outside /code, so mounting the code folder
# during development doesn't hide the installed packages
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_LINK_MODE=copy \
    PATH="/opt/venv/bin:$PATH"

# Install packages first: Docker caches this step, so it only reruns
# when pyproject.toml or uv.lock change
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project

# Then copy the code
COPY app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
