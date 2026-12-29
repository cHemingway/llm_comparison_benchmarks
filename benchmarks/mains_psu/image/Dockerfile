# The models' image for the mains supply task: the agent CLIs, KiCad and ngspice.
#   docker build -t bench-mains-psu:local benchmarks/mains_psu/image
FROM bench-agents:local

# KiCad's own repository for Ubuntu, which has the newest 10.0 release (10.0.9 in December 2026).
RUN apt-get update \
    && apt-get install -y --no-install-recommends software-properties-common gnupg \
    && add-apt-repository -y ppa:kicad/kicad-10.0-releases \
    && apt-get install -y --no-install-recommends kicad kicad-symbols kicad-footprints \
        ngspice default-jre-headless python3-venv xz-utils zip \
    && rm -rf /var/lib/apt/lists/*
RUN kicad-cli version && python3 -c "import pcbnew" && ngspice --version
