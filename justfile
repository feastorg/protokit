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

# ERC and DRC every item against checks/kicad-baseline.json (needs kicad-cli; CI runs it in the pinned KiCad image)
kicad:
    python3 scripts/kicad_check.py

# Record checks/kicad-baseline.json from scratch, with the KiCad version CI runs
kicad-baseline:
    python3 scripts/kicad_check.py --write

# Gerbers and drill files of every released board, one zip each, in build/outputs (needs kicad-cli)
outputs:
    python3 scripts/build_outputs.py
