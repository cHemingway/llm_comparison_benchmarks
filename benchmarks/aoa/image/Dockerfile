# The models' image for the AoA receiver task: the agent CLIs, KiCad and openEMS.
#   docker build -t bench-openems-gpu:local benchmarks/aoa/openems-gpu-image
#   docker build -t bench-aoa:local benchmarks/aoa/image
FROM bench-openems-gpu:local AS openems

FROM bench-agents:local

# KiCad's own repository for Ubuntu, which has the newest 10.0 release (10.0.9 in December 2026).
RUN apt-get update \
    && apt-get install -y --no-install-recommends software-properties-common gnupg \
    && add-apt-repository -y ppa:kicad/kicad-10.0-releases \
    && apt-get install -y --no-install-recommends kicad kicad-symbols kicad-footprints \
        default-jre-headless python3-venv xz-utils zip \
        libhdf5-dev libboost-all-dev libtinyxml-dev libvtk9-dev \
    && rm -rf /var/lib/apt/lists/*

COPY --from=openems /opt/openEMS /opt/openEMS
ENV PATH="/opt/openEMS/bin:${PATH}"
RUN kicad-cli version && python3 -c "import pcbnew" && /opt/openEMS/venv/bin/python -c "import openEMS, CSXCAD"
