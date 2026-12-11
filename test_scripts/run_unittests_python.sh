#!/bin/bash

UNRECOVERABLE_ERROR_EXIT_CODE=69

# Validate arguments
if [ -z "$1" ]; then
  echo "Error: No build folder name provided."
  echo "Usage: $0 <build_folder>"
  exit $UNRECOVERABLE_ERROR_EXIT_CODE
fi

# Resolve the Python interpreter (do not rely on a shell alias for `python`)
PYTHON="$(command -v python3 || command -v python)"
if [ -z "$PYTHON" ]; then
  echo "Error: Python interpreter not found on PATH."
  exit $UNRECOVERABLE_ERROR_EXIT_CODE
fi
echo "Using Python interpreter: $PYTHON"
"$PYTHON" --version

current_dir=$(pwd)
echo "Current directory: $current_dir"
echo "Build folder name: $1"
echo "--------------------------------"

PYTHON_BUILD_SUBFOLDER="/tmp/python_$(basename "$1")"

# Stage a clean copy of the build into an isolated working folder
if [ -d "$PYTHON_BUILD_SUBFOLDER" ]; then
  find "$PYTHON_BUILD_SUBFOLDER" -mindepth 1 -exec rm -rf {} +
else
  mkdir -p "$PYTHON_BUILD_SUBFOLDER"
fi
cp -R "$1"/* "$PYTHON_BUILD_SUBFOLDER"

cd "$PYTHON_BUILD_SUBFOLDER" 2>/dev/null
if [ $? -ne 0 ]; then
  printf "Error: Python build folder '%s' does not exist.\n" "$PYTHON_BUILD_SUBFOLDER"
  exit $UNRECOVERABLE_ERROR_EXIT_CODE
fi

# Install dependencies only if the build declares any (stdlib-only builds have none)
if [ -f "requirements.txt" ]; then
  echo "Installing requirements..."
  "$PYTHON" -m pip install -r requirements.txt
fi

echo "Running Python unit tests in $PYTHON_BUILD_SUBFOLDER..."
output=$(timeout 120s "$PYTHON" -m unittest discover -b -v 2>&1)
exit_code=$?

if [ $exit_code -eq 124 ]; then
  printf "\nError: Unit tests timed out after 120 seconds.\n"
  exit $exit_code
fi

echo "$output"
exit $exit_code
