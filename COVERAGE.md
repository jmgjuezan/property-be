# Code Coverage Standards & Guidelines

This document outlines the coverage targets, configuration standards, reporting workflows, and CI/CD quality gates for the `property-be` FastAPI backend application.

---

## 1. Overview & Objectives

Code coverage measures the percentage of backend code executed during automated test runs. Maintaining high, meaningful test coverage ensures:
* **Regression Prevention**: Code changes do not silently break existing functionality.
* **Dead Code Identification**: Redundant, unreachable, or obsolete code is identified and removed.
* **Branch Verification**: Both success and failure branches of conditional logic (`if/else`, `try/except`, validation rules) are validated.

> **Target Standard**:
> * **Project-Wide Minimum**: **>= 80%** overall coverage.
> * **Critical Layers (`app/util/`, `app/model/`, `app/schema/`)**: **>= 90%** coverage.
> * **Controller Layer (`app/controller/`)**: **>= 85%** coverage.

---

## 2. Tooling & Installation

The project uses `pytest-cov`, which integrates the industry-standard `coverage.py` directly into `pytest`.

### Installation
Add `pytest-cov` to your active virtual environment:
```bash
pip install pytest-cov
```

Ensure it is tracked in `requirements.txt`:
```bash
pytest-cov>=5.0.0
```

---

## 3. Configuration Standards

Coverage configuration should be defined in `.coveragerc` or `pyproject.toml` at the repository root.

### Recommended Configuration (`.coveragerc`)

```ini
[run]
# Only measure coverage in the application package
source = app
branch = True
omit =
    app/**/__init__.py
    app/db/database.py

[report]
# Fail the test suite if overall coverage falls below the threshold
fail_under = 80
precision = 2
show_missing = True
skip_empty = True

# Patterns to exclude from coverage calculation
exclude_lines =
    pragma: no cover
    def __repr__
    raise NotImplementedError
    if __name__ == .__main__.:
    if TYPE_CHECKING:
    pass

[html]
directory = htmlcov
title = Property Management Backend Coverage Report

[xml]
output = coverage.xml
```

### Branch Coverage (`branch = True`)
Line coverage only verifies that a line was visited. **Branch coverage** ensures every path through a conditional statement is tested:

```python
# Line coverage passes if property_id length is checked,
# but branch coverage verifies both True AND False branches are tested:
if len(property_id) < 24:
    return api_response(data=None, message="No property found")  # Branch A
result = repository.find_one(property_id)                         # Branch B
```

---

## 4. Execution Commands & Workflows

### 4.1 Quick Terminal Report with Missing Lines
Run tests with branch coverage and identify which specific lines were skipped:
```bash
pytest --cov=app --cov-branch --cov-report=term-missing
```

**Example Output:**
```text
Name                                   Stmts   Miss Branch BrPart  Cover   Missing
----------------------------------------------------------------------------------
app/controller/property_controller.py     32      2      4      1    92%   34, 38
app/model/property_model.py               28      1      2      0    97%   33
app/schema/property_schema.py             11      0      0      0   100%
app/util/response_wrapper.py               3      0      0      0   100%
app/util/security_helper.py               18      1      0      0    94%   25
----------------------------------------------------------------------------------
TOTAL                                    155      6     10      2    95%
```
* **Stmts**: Total statements.
* **Miss**: Statements not executed.
* **Branch**: Total conditional branches.
* **BrPart**: Partial branches (e.g. `if` executed, but `else` never taken).
* **Missing**: Exact line numbers not covered by tests.

### 4.2 Interactive HTML Report
Generate a visual, line-by-line colored HTML report:
```bash
pytest --cov=app --cov-report=html
```
* Open `htmlcov/index.html` in your browser.
* Green lines: Covered by tests.
* Red lines: Never executed.
* Yellow lines: Partial branch coverage.

### 4.3 Generating XML for CI/CD
Generate machine-readable XML for automated PR analysis tools (e.g. Codecov, SonarQube, GitHub Actions):
```bash
pytest --cov=app --cov-report=xml
```

---

## 5. Coverage Guidelines by Layer

| Layer | Target Coverage | Key Focus Areas |
| :--- | :--- | :--- |
| **`app/schema/`** | **>= 90%** | Boundary conditions (`min_length`, `ge`, `le`), invalid formats, serialization aliases (`to_camel`). |
| **`app/util/`** | **>= 90%** | Token expiry, incorrect passwords, invalid date formats, edge-case date conversions. |
| **`app/model/`** | **>= 90%** | CRUD queries, soft-deleted document exclusion, update field stripping (`None` removal). |
| **`app/controller/`** | **>= 85%** | Status code verification (`200`, `201`, `204`, `401`, `404`, `422`), response envelope structure. |

---

## 6. How to Address Missing Coverage

1. **Locate the Missing Lines**:
   Run `pytest --cov=app --cov-report=term-missing` and note the numbers under `Missing`.
2. **Inspect the Execution Path**:
   Identify whether the missing lines represent:
   * **Unhandled Error Scenarios**: E.g., user not found, invalid token, record does not exist.
   * **Edge-Case Branches**: E.g., empty query results (`len(results) == 0`).
   * **Dead Code**: Code that is no longer invoked and should be deleted.
3. **Write a Targeted Unit or Integration Test**:
   Write a dedicated test in `test/unit/` or `test/integration/` targeting that specific edge case.
4. **Re-run Coverage**:
   Ensure the missing lines are covered and the coverage percentage increases.

---

## 7. CI/CD Quality Gate (GitHub Actions Example)

Add coverage enforcement to your continuous integration pipeline to prevent regressions:

```yaml
# .github/workflows/test.yml
name: Backend Test & Coverage

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      mongodb:
        image: mongo:7.0
        ports:
          - 27017:27017

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
          cache: "pip"

      - name: Install Dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest-cov

      - name: Run Tests with Coverage Enforcement
        env:
          DATABASE_URL: "mongodb://localhost:27017"
          SECRET_KEY: "ci-test-secret-key"
          ALGORITHM: "HS256"
        run: |
          pytest --cov=app --cov-branch --cov-report=term-missing --cov-report=xml --cov-fail-under=80

      - name: Upload Coverage Artifact
        uses: actions/upload-artifact@v4
        with:
          name: coverage-report
          path: coverage.xml
```
