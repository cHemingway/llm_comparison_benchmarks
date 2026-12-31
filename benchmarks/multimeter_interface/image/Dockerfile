# Neutral tools for the circuit design tasks, on top of the agent CLIs:
#   docker build -t bench-multimeter_interface:local benchmarks/multimeter_interface/image
# No circuit design software is installed on purpose, so the image doesn't steer the agent's choice.
FROM bench-agents:local

RUN apt-get update \
    && apt-get install -y --no-install-recommends poppler-utils default-jre-headless python3-venv \
        software-properties-common gnupg xz-utils zip \
    && rm -rf /var/lib/apt/lists/*
