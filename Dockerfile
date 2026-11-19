# wardrobe-teller in a container: migrates, then serves on port 8000.
FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# A user of its own, with the owner's uid and gid, so what it writes in /data is theirs.
ARG APP_UID=1000
ARG APP_GID=1000
RUN groupadd --gid "${APP_GID}" wardrobe \
    && useradd --uid "${APP_UID}" --gid "${APP_GID}" --create-home --shell /bin/bash wardrobe \
    && mkdir -p /data \
    && chown wardrobe:wardrobe /data

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/app/.venv
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev
COPY . .

USER wardrobe
ENV PATH="/app/.venv/bin:${PATH}" \
    PYTHONUNBUFFERED=1 \
    WARDROBE_DATA_DIR=/data

EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate --noinput && exec gunicorn wardrobe.wsgi --bind 0.0.0.0:8000 --workers 2"]
