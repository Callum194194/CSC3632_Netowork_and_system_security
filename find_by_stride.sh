#!/usr/bin/env bash
# Usage: ./find_by_stride.sh "Tampering"
if [ -z "$1" ]; then
  echo "Usage: $0 \"<STRIDE category>\""
  exit 1
fi
query="$1"
matches=$(grep -i -l -- "$query" */README.md 2>/dev/null)
if [ -z "$matches" ]; then
  echo "No attacks found matching: $query"
  exit 0
fi
echo "Attacks matching '$query':"
echo "$matches" | sed 's#/README.md##'
