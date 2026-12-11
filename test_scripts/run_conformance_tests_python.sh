#!/bin/bash

UNRECOVERABLE_ERROR_EXIT_CODE=69

# Validate arguments
if [ -z "$1" ]; then
  printf "Error: No build folder name provided.\n"
  printf "Usage: %s <build_folder> <conformance_tests_folder>\n" "$0"
  exit $UNRECOVERABLE_ERROR_EXIT_CODE
fi
if [ -z "$2" ]; then
  printf "Error: No conformance tests folder provided.\n"
  printf "Usage: %s <build_folder> <conformance_tests_folder>\n" "$0"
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
echo "Conformance tests folder name: $2"
echo "--------------------------------"

PYTHON_BUILD_SUBFOLDER="/tmp/python_$(basename "$1")"
CONFORMANCE_TESTS_FOLDER="/tmp/conformance_tests_$(basename "$2")"

# Stage a clean copy of the conformance tests into an isolated working folder
echo "Preparing conformance tests folder: $CONFORMANCE_TESTS_FOLDER"
mkdir -p "$CONFORMANCE_TESTS_FOLDER"
find "$CONFORMANCE_TESTS_FOLDER" -mindepth 1 -exec rm -rf {} +
cp -R "$2"/* "$CONFORMANCE_TESTS_FOLDER"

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

printf "Running Python conformance tests from %s...\n\n" "$CONFORMANCE_TESTS_FOLDER"
output=$("$PYTHON" -m unittest discover -b -s "$CONFORMANCE_TESTS_FOLDER" 2>&1)
exit_code=$?

echo "$output"

# The renderer must never be told "green" when nothing ran
if echo "$output" | grep -q "Ran 0 tests in"; then
  printf "\nError: No conformance tests discovered.\n"
  exit 1
fi

exit $exit_code
