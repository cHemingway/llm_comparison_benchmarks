#!/bin/bash
# Runs in the verifier container with the agent's /app restored. Reward: the share of checks passed.
mkdir -p /logs/verifier
echo 0 > /logs/verifier/reward.txt
python /tests/score.py /app/output /logs/verifier
