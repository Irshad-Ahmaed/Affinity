#!/bin/bash

# Ask for URL if not provided
if [ -z "$1" ]; then
  read -p "Enter CSV URL: " URL
else
  URL="$1"
fi

# Check for URL argument
if [ -z "$URL" ]; then
  echo "Error: No URL provided."
  read -p "Press Enter to exit..."
  exit 1
fi

# Download CSV to a temp file
TMPFILE=$(mktemp)

echo "Downloading data..."
curl -s "$URL" -o "$TMPFILE"

if [ ! -s "$TMPFILE" ]; then
  echo "Download failed."
  read -p "Press Enter to exit..."
  exit 1
fi

# Process CSV:
# - remove header
# - extract columns: Security (company), Headquarters Location, Founded
awk -F',' '
  NR > 1 {
    # Company name with possible commas inside quotes
    company = $2
    location = $5
    founded = $8
    # Remove quotes
    gsub(/"/,"",company)
    gsub(/"/,"",location)
    gsub(/"/,"",founded)
    # Print only if founded is a number
    if (founded ~ /^[0-9]+$/)
      print founded " | " company " | " location
  }
' "$TMPFILE" | sort -n

# Clean up
rm "$TMPFILE"

read -p "Press Enter to exit..."