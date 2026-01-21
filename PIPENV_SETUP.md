# Dependency Management Guide

## Using Pipenv

Pipenv is a tool that combines pip and virtualenv to provide a more secure and reproducible dependency management system.

### Installation

Install Pipenv:
```bash
pip install pipenv
```

### Setup with Pipenv

1. **Install all dependencies** (including dev dependencies):
```bash
pipenv install --dev
```

2. **Install only production dependencies**:
```bash
pipenv install
```

3. **Activate the virtual environment**:
```bash
pipenv shell
```

4. **Run commands within the environment** (without activating shell):
```bash
pipenv run python train.py
pipenv run python predict.py
pipenv run pytest test_predict.py
```

### Updating Dependencies

To update dependencies while maintaining locked versions:
```bash
pipenv update
```

To update specific package:
```bash
pipenv install --upgrade pandas
```

### Files Description

- **Pipfile**: Defines project dependencies with flexible version constraints
  - `[packages]`: Production dependencies
  - `[dev-packages]`: Development and testing dependencies
  
- **Pipfile.lock**: Auto-generated file with pinned versions for reproducibility (create with `pipenv lock`)

- **requirements.txt**: Alternative format for pip installation

## Using pip with requirements.txt

If you prefer traditional pip:

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Project Dependencies

### Production Dependencies
- **pandas**: Data manipulation and CSV handling
- **numpy**: Numerical computing
- **scikit-learn**: Machine learning preprocessing (StandardScaler)
- **tensorflow**: Deep learning and model management
- **kagglehub**: Download forex datasets
- **fastapi**: REST API framework
- **uvicorn**: ASGI server for FastAPI
- **pydantic**: Data validation

### Development Dependencies
- **pytest**: Testing framework
- **pytest-cov**: Code coverage reporting
- **black**: Code formatter
- **flake8**: Code linter
- **mypy**: Static type checker
- **httpx**: HTTP client for testing

## Recommended Workflow

1. **Development**: Use `pipenv shell` to activate environment
2. **Testing**: Run `pipenv run pytest test_predict.py`
3. **Production**: Use `pipenv install` to install only production deps
4. **Deployment**: Include `Pipfile` and `Pipfile.lock` in version control

## Generating Pipfile.lock

To lock all current dependency versions:
```bash
pipenv lock
```

This creates a `Pipfile.lock` file that ensures everyone uses the same versions.
