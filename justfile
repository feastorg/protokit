# protokit task runner

set dotenv-load := false

# Show available recipes
default:
    @just --list

# Validate every item.yaml, check docs/catalog.md is current, run the tests (CI-equivalent; needs uv and the lib/ submodule)
check:
    uv run --locked python scripts/catalog.py --check
    uv run --locked python -m unittest discover -s tests

# Rebuild docs/catalog.md from the item.yaml files
catalog:
    python3 scripts/catalog.py --write

# Write the board files of the items generated with pkidl (needs uv and the lib/ submodule)
generate:
    uv run --locked python scripts/generate.py

# Rewrite the drawn boards' fp-lib-tables and the schematics' sym-lib-tables from the libraries they use
lib-tables:
    uv run --locked python scripts/generate.py --drawn-tables

# ERC and DRC every item against checks/kicad-baseline.json (needs kicad-cli; CI runs it in the pinned KiCad image)
kicad: generate
    python3 scripts/kicad_check.py

# Record checks/kicad-baseline.json from scratch, with the KiCad version CI runs
kicad-baseline: generate
    python3 scripts/kicad_check.py --write

# Gerbers and drill files of every released board, one zip each, in build/outputs (needs kicad-cli)
outputs: generate
    python3 scripts/build_outputs.py
