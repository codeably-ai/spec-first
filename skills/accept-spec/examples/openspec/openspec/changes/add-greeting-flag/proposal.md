# Change: Add a --shout flag to the greeting

## Why
The greeting is easy to miss in a busy terminal; users ask for a louder form.

## What Changes
- `greet` takes an optional `--shout` flag that prints the greeting in capitals with an exclamation mark.
- Without the flag the greeting stays as it is.

## Impact
- Affected specs: greeting
- Affected code: src/greet.py
