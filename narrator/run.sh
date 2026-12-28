#!/bin/sh
# Start the Gettysburg Narrator service (default :8101).
cd "$(dirname "$0")" && exec python3 service.py
