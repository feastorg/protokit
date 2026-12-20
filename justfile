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

# Write the board files of the items generated with pkidl (needs uv and the lib/ submodule)
generate:
    uv run --frozen python scripts/generate.py

# ERC and DRC every item against checks/kicad-baseline.json (needs kicad-cli; CI runs it in the pinned KiCad image)
kicad: generate
    python3 scripts/kicad_check.py

# Record checks/kicad-baseline.json from scratch, with the KiCad version CI runs
kicad-baseline: generate
    python3 scripts/kicad_check.py --write

# Gerbers and drill files of every released board, one zip each, in build/outputs (needs kicad-cli)
outputs: generate
    python3 scripts/build_outputs.py
