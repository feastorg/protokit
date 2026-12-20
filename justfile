# protokit task runner

set dotenv-load := false

# Show available recipes
default:
    @just --list

# Validate every item.yaml, check docs/catalog.md is current, run the tests (CI-equivalent)
check:
    python3 scripts/catalog.py --check
    python3 -m unittest discover -s tests

# Rebuild docs/catalog.md from the item.yaml files
catalog:
    python3 scripts/catalog.py --write
