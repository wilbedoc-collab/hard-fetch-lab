# hard-fetch-lab

Multi-probe retrieval and blocked-web recovery experiments from MacMiniBot.

## What this repo contains

- `macminibot_retrieval/` - the current hard-fetch engine
- `reports/hard_fetch_real_cases/` - first real-case comparison report
- `reports/hard_fetch_10_real_tests/` - 10-case real-world comparison report
- `reports/hard_fetch_10_hardmode_tests/` - hardmode test report
- `reports/hard_fetch_10_hardmode_tests_v2/` - fidelity-aware hardmode rerun report

## Current direction

This project is optimizing for:
- multi-probe retrieval
- blocked-web recovery
- fidelity-aware verdicts
- false-OK prevention

## Current status

The engine is no longer just a simple fetch wrapper.
It now includes:
- domain-aware routing
- candidate bundle comparison
- fidelity evaluation
- lift category classification
- regression locking for false OK prevention

## Notes

This is still an active experimental repo.
Some domains remain stronger than others.
The design goal is not “read absolutely everything”, but “probe aggressively and only say OK when OK is deserved.”
