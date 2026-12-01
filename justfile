set shell := ["powershell.exe", "-c"]

run PUZZLE_NUMBER:
    uv run src/advent/main.py {{PUZZLE_NUMBER}}

test *FLAGS:
    uv run pytest --html=test_reports/report.html --cov=advent --cov-report=lcov:lcov.info {{FLAGS}} tests/