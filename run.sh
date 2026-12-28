#!/bin/bash
set -e
python3 x_scan.py
git config user.name xscan-bot
git config user.email bot-local
git add data/
git diff --cached --quiet || git commit -m "X scan data [skip ci]"
git push
