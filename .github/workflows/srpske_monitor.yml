name: monitor Pošta Srpske

on:
  workflow_dispatch:
  schedule:
    - cron: "17 6 * * *"

permissions:
  contents: write

jobs:
  update:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v5

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - run: python3 -m pip install -r requirements.txt

      - run: python3 srpske_monitor.py

      - run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add output_srpske.txt
          if git diff --cached --quiet; then
            echo "No changes to output_srpske.txt"
          else
            git commit -m "Update Pošta Srpske country list"
            git push
          fi
