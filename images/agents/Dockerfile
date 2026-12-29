# Base image with the agent CLIs preinstalled, shared by every task:
#   docker build -t bench-agents:local images/agents
# It is a tagged image, so Docker's automatic build-cache trimming leaves it alone.
# To upgrade, change the versions here and rebuild.
FROM ubuntu:24.04

ARG CLAUDE_CODE_VERSION=2.1.355
ARG CODEX_VERSION=0.179.0
ARG PI_VERSION=1.11.0
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl git procps ripgrep poppler-utils \
        build-essential jq python3 unzip \
    && rm -rf /var/lib/apt/lists/*

# Same locations Harbor's own installers use: nvm under /root, Claude Code in ~/.local/bin.
RUN curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.2/install.sh | bash \
    && . /root/.nvm/nvm.sh \
    && nvm install 22 && nvm alias default 22 \
    && npm install -g @openai/codex@${CODEX_VERSION} \
    && npm install -g --ignore-scripts @earendil-works/pi-coding-agent@${PI_VERSION} \
    && ln -sf "$(command -v node)" "$(command -v codex)" /usr/local/bin/

RUN curl -fsSL https://downloads.claude.ai/claude-code-releases/bootstrap.sh | bash -s -- ${CLAUDE_CODE_VERSION}
ENV PATH="/root/.local/bin:${PATH}"

# uv and uvx, pinned, copied from the official image.
COPY --from=ghcr.io/astral-sh/uv:0.11.29 /uv /uvx /usr/local/bin/

# Google's Antigravity CLI, from the same release files Harbor's installer uses.
ARG ANTIGRAVITY_VERSION=1.6.3
RUN curl -fsSL "https://github.com/google-antigravity/antigravity-cli/releases/download/${ANTIGRAVITY_VERSION}/agy_cli_linux_x64.tar.gz" \
        | tar -xz -C /tmp antigravity \
    && install -D -m 755 /tmp/antigravity /opt/antigravity-openrouter/agy-original && rm /tmp/antigravity
# Its agy script starts a small adapter when the config points at OpenRouter: see adapter.py.
COPY antigravity-openrouter/ /opt/antigravity-openrouter/
RUN sed -i 's/\r$//' /opt/antigravity-openrouter/agy && chmod +x /opt/antigravity-openrouter/agy \
    && ln -s /opt/antigravity-openrouter/agy /root/.local/bin/agy \
    && AGY_CLI_DISABLE_AUTO_UPDATE=true agy --version
