set shell := ["powershell.exe", "-c"]

run PUZZLE_NUMBER OVERRIDE_PATH="NONE":
    uv run src/advent/main.py {{PUZZLE_NUMBER}} --override-path {{OVERRIDE_PATH}}

test PATH="tests/" *FLAGS:
    uv run pytest --html=test_reports/report.html --cov=advent --cov-report=lcov:lcov.info {{FLAGS}} {{PATH}}