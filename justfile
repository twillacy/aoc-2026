set shell := ["powershell.exe", "-c"]

run PUZZLE_NUMBER:
    uv run src/advent/puzzle_{{PUZZLE_NUMBER}}.py

test *FLAGS:
    uv run pytest --html=test_reports/report.html --cov=inflationcalc --cov-report=lcov:lcov.info {{FLAGS}} tests/