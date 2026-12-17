# Repository Coverage

[Full report](https://htmlpreview.github.io/?https://github.com/MartinPdeS/TypedUnit/blob/python-coverage-comment-action-data/htmlcov/index.html)

| Name                      |    Stmts |     Miss |   Branch |   BrPart |      Cover |   Missing |
|-------------------------- | -------: | -------: | -------: | -------: | ---------: | --------: |
| TypedUnit/compiler.py     |      106 |        8 |       60 |        9 |     89.76% |48, 68, 82, 134, 144, 152, 163, 167, 169-\>156 |
| TypedUnit/constraints.py  |       37 |        1 |        2 |        1 |     94.87% |        84 |
| TypedUnit/engine.py       |      106 |        5 |       72 |        5 |     94.38% |69, 95, 117, 123, 135 |
| TypedUnit/helper.py       |       53 |        1 |       12 |        1 |     96.92% |        17 |
| TypedUnit/integrations.py |       19 |        1 |        6 |        3 |     84.00% |13-\>exit, 15-\>13, 38 |
| TypedUnit/mypy\_plugin.py |       33 |       33 |       16 |        0 |      0.00% |      3-47 |
| TypedUnit/shapes.py       |       47 |        3 |       22 |        2 |     92.75% |31, 42, 149 |
| TypedUnit/units.py        |      152 |       13 |       30 |        6 |     88.46% |18, 92, 97, 105, 115-121, 126, 168 |
| TypedUnit/validation.py   |       27 |        3 |        8 |        1 |     82.86% |   111-113 |
| **TOTAL**                 |  **607** |   **68** |  **228** |   **28** | **86.11%** |           |

3 files skipped due to complete coverage.


## Setup coverage badge

Below are examples of the badges you can use in your main branch `README` file.

### Direct image

[![Coverage badge](https://raw.githubusercontent.com/MartinPdeS/TypedUnit/python-coverage-comment-action-data/badge.svg)](https://htmlpreview.github.io/?https://github.com/MartinPdeS/TypedUnit/blob/python-coverage-comment-action-data/htmlcov/index.html)

This is the one to use if your repository is private or if you don't want to customize anything.

### [Shields.io](https://shields.io) Json Endpoint

[![Coverage badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/MartinPdeS/TypedUnit/python-coverage-comment-action-data/endpoint.json)](https://htmlpreview.github.io/?https://github.com/MartinPdeS/TypedUnit/blob/python-coverage-comment-action-data/htmlcov/index.html)

Using this one will allow you to [customize](https://shields.io/endpoint) the look of your badge.
It won't work with private repositories. It won't be refreshed more than once per five minutes.

### [Shields.io](https://shields.io) Dynamic Badge

[![Coverage badge](https://img.shields.io/badge/dynamic/json?color=brightgreen&label=coverage&query=%24.message&url=https%3A%2F%2Fraw.githubusercontent.com%2FMartinPdeS%2FTypedUnit%2Fpython-coverage-comment-action-data%2Fendpoint.json)](https://htmlpreview.github.io/?https://github.com/MartinPdeS/TypedUnit/blob/python-coverage-comment-action-data/htmlcov/index.html)

This one will always be the same color. It won't work for private repos. I'm not even sure why we included it.

## What is that?

This branch is part of the
[python-coverage-comment-action](https://github.com/marketplace/actions/python-coverage-comment)
GitHub Action. All the files in this branch are automatically generated and may be
overwritten at any moment.