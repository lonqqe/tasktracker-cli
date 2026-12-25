#!/usr/bin/env bash
set -e
python main.py --help
python main.py -i data/input.json --mode process --min-priority 3 -v
python main.py -i data/input.json --mode analyze --status open
python main.py -i data/input.json --mode stats
