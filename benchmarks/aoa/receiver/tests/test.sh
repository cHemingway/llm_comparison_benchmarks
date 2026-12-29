#!/bin/bash
# Runs in the verifier container with the agent's /app restored. Reward: see score.py.
mkdir -p /logs/verifier
echo 0 > /logs/verifier/reward.txt
nvidia-smi -L > /dev/null 2>&1 || export SIM_ENGINE=cpu SIM_WORKERS=4
/opt/openEMS/venv/bin/python /tests/score.py /app/output /logs/verifier
