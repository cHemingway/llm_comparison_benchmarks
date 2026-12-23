FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.11.29 /uv /usr/local/bin/uv

RUN uv pip install --system gerbonara==1.6.3 shapely==2.1.2

WORKDIR /app

COPY . /tests/
