# What's this?

My solutions to Advent of Code 2026.

https://adventofcode.com/

# Dependencies

The main puzzle set is run in Python via [uv](https://docs.astral.sh/uv/).

I use [just](https://github.com/casey/just) as a command runner to simplify remembering commands for things.

Some novelty solves of certain puzzles are implemented in the [Rockstar programming language](https://codewithrockstar.com/) (see below).

## Optional extras

### pre-commit

This repo uses [pre-commit](https://pre-commit.com/) to ensure consistent formatting and linting (using [ruff](https://docs.astral.sh/ruff/) for both)

Install it using your preferred Python package manager. I used [pipx](https://pipx.pypa.io/stable/):

```
pipx install pre-commit
```

And then make sure to install the hooks by running this inside your clone:

```
pre-commit install
```

You can make sure all files are in good shape by running the hooks everywhere (but that shouldn't be necessary as all my commits run these hooks):

```
pre-commit run --all-files
```

The config is tested and working with:

```
pre-commit --version
pre-commit 4.3.0
```

### graphviz

The debugging for some days uses [pygraphviz](https://pypi.org/project/graphviz/), so you _might_ need the [graphviz](https://www.graphviz.org/) binaries installed to even run those days - not sure how lazily it's evaluated.

I _think_ you can at least run the solutions and only trigger the graphviz binary requirement when trying to view the debug graphs.

I happen to use [choco](https://chocolatey.org/) for some stuff, so I just did:

```
choco install graphviz
```

# Usage

## Main puzzle runner

Run a single puzzle with its canonical input (puzzles are specified as `<day>.<part>`):

```
just run 3.1
```

Run a single puzzle with custom data for testing:

```
just run 3.1 tests\test_data\examples\day_03\3.1.01.txt
```

## Tests

Run all tests:

```
just test
```

Run a specific test:

```
just test tests/test_puzzles.py::test_examples[3.2]
```

## Rockstar

In which I try to re-solve some puzzles with the [Rockstar programming language](https://codewithrockstar.com/).

So far I've only done the day 1 example in this manner, I need to set up some Python harness that will pass the full puzzle data in for me.

Note also the input format is different (comma-separated not newline-separated). That's just for my convenience while developing, I'll bring that back around to standard format once the above is done.

```
rockstar .\rock\puzzle_01.rock 57,57,55,57,76,78,57,45,43,78,43,76,43,78,57,45,57,76,43,43,76
186276
```

The rockstar version these are written against is:

```
rockstar --version
v2.0.51
```
