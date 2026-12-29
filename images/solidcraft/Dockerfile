# SolidCraft CLI + PrusaSlicer on top of the agent CLIs:
#   docker build -t bench-solidcraft:local images/solidcraft
FROM bench-agents:local

ARG SOLIDCRAFT_VERSION=0.70.0
ARG CLI_SHA256=673912e367351a49bf4f58559508be53e22372fbb785bbdb9a438c5c567003ff
ARG WHEEL_SHA256=1e08064f57dc131b3dbc1d10c7f66bf9f9646ad9e7058a45f8361dcb13de76cf
ARG RELEASES=https://github.com/tangency-labs/solidcraft/releases/download

RUN apt-get update \
    && apt-get install -y --no-install-recommends prusa-slicer \
    && rm -rf /var/lib/apt/lists/*

RUN cd /tmp \
    && curl -fsSLo cli.tar.gz "$RELEASES/v$SOLIDCRAFT_VERSION/solidcraft-cli-$SOLIDCRAFT_VERSION-linux-x86_64.tar.gz" \
    && echo "$CLI_SHA256  cli.tar.gz" | sha256sum -c \
    && mkdir -p /opt/solidcraft && tar -xzf cli.tar.gz -C /opt/solidcraft \
    && ln -s "$(find /opt/solidcraft -name solidcraft-cli -type f | head -1)" /usr/local/bin/solidcraft-cli \
    && whl="solidcraft-$SOLIDCRAFT_VERSION-py3-none-any.whl" \
    && curl -fsSLo "$whl" "$RELEASES/v$SOLIDCRAFT_VERSION/$whl" \
    && echo "$WHEEL_SHA256  $whl" | sha256sum -c \
    && uv pip install --system --break-system-packages "./$whl" numpy scipy trimesh shapely networkx \
    && rm -rf /tmp/*

COPY mini_profile.py /opt/slicer/
RUN python3 /opt/slicer/mini_profile.py /opt/slicer/mini.ini

RUN solidcraft-cli --version
