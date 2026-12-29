FROM bench-openems-gpu:local

# test.sh changes the engine to cpu if there is no NVIDIA card. The scores are the same, and it takes twice as long.
ENV SIM_ENGINE=gpu SIM_WORKERS=2

WORKDIR /app

COPY . /tests/
