# 🌳 Git Workflow Guide - Visual Web Scraper

**Professional Git workflow with main and production branches**

---

## Table of Contents
1. [Branch Strategy](#branch-strategy)
2. [Initial Setup](#initial-setup)
3. [Daily Development Workflow](#daily-development-workflow)
4. [Release Process](#release-process)
5. [Hotfix Workflow](#hotfix-workflow)
6. [Best Practices](#best-practices)

---

## Branch Strategy

### Branch Overview

```
main (development)
  ├── feature/add-new-target
  ├── feature/improve-ocr
  └── feature/add-tests

production (stable releases)
  └── hotfix/fix-critical-bug
```

### Branch Purposes

| Branch | Purpose | Protected | Auto-deploy |
|--------|---------|-----------|-------------|
| `main` | Active development, tested features | ✅ Yes | 🔶 Staging |
| `production` | Production-ready stable code | ✅ Yes | ✅ Production |
| `feature/*` | New features in development | ❌ No | ❌ No |
| `hotfix/*` | Critical bug fixes for production | ❌ No | ❌ No |

---

## Initial Setup

### 1. Clone Repository

```bash
git clone https://github.com/morganmadelaine/visual-web-scraper.git
cd visual-web-scraper
```

### 2. Setup Branches Locally

```bash
# Create main branch (if not exists)
git checkout -b main

# Create production branch
git checkout -b production

# Push both branches to remote
git push -u origin main
git push -u origin production

# Set main as default branch
git checkout main
```

### 3. Configure Git

```bash
# Set your identity
git config user.name "Morgan Madelaine"
git config user.email "morgan.madelaine1@gmail.com"

# Set default branch
git config init.defaultBranch main

# Enable color UI
git config --global color.ui auto
```

### 4. Setup Branch Protection (GitHub)

**For `main` branch:**
1. Go to Settings → Branches → Add rule
2. Branch name pattern: `main`
3. Enable:
   - ✅ Require pull request reviews before merging
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging

**For `production` branch:**
1. Add rule for `production`
2. Enable:
   - ✅ Require pull request reviews before merging
   - ✅ Require status checks to pass before merging
   - ✅ Include administrators

---

## Daily Development Workflow

### Scenario 1: Adding a New Feature

**Step 1: Create Feature Branch**

```bash
# Start from main
git checkout main
git pull origin main

# Create feature branch
git checkout -b feature/add-stock-scraper

# Verify branch
git branch
```

**Step 2: Develop Feature**

```bash
# Make changes to code
vim src/scraper.py
vim config/config.yaml

# Test your changes
pytest tests/
python -m src.scraper --targets stock_market

# Stage changes
git add src/scraper.py config/config.yaml

# Commit with descriptive message
git commit -m "feat: add stock market scraper with Yahoo Finance support

- Added stock_market target configuration
- Implemented price parsing for USD format
- Added percentage change extraction
- Tests passing with 95% coverage"
```

**Step 3: Push Feature Branch**

```bash
# Push to remote
git push -u origin feature/add-stock-scraper
```

**Step 4: Create Pull Request**

1. Go to GitHub repository
2. Click "Pull requests" → "New pull request"
3. Base: `main` ← Compare: `feature/add-stock-scraper`
4. Fill PR template:

```markdown
## Description
Add stock market scraper for Yahoo Finance

## Changes
- Added stock_market target in config.yaml
- Implemented USD price parsing in data_processor.py
- Added unit tests for stock data extraction

## Testing
- [ ] Unit tests passing
- [ ] Manual testing with AAPL, MSFT tickers
- [ ] Screenshots saved correctly

## Screenshots
[Attach screenshot of scraping results]

## Related Issues
Closes #12
```

5. Request review from teammate (or self-review if solo)
6. Wait for CI checks to pass

**Step 5: Merge to Main**

```bash
# After PR approval
# Click "Merge pull request" on GitHub

# Or via command line:
git checkout main
git pull origin main
git merge --no-ff feature/add-stock-scraper
git push origin main

# Delete feature branch
git branch -d feature/add-stock-scraper
git push origin --delete feature/add-stock-scraper
```

---

### Scenario 2: Quick Bug Fix

**For non-critical bugs in development:**

```bash
# Create fix branch from main
git checkout main
git pull origin main
git checkout -b fix/ocr-confidence-threshold

# Make fix
vim src/vision.py

# Test
pytest tests/test_vision.py

# Commit
git add src/vision.py
git commit -m "fix: correct OCR confidence threshold calculation

Previously was using integer division instead of float,
causing confidence to always be 0 or 1.

Fixes #15"

# Push and create PR
git push -u origin fix/ocr-confidence-threshold
```

---

## Release Process

### Creating a Release (Main → Production)

**When to release:**
- After several features are tested and stable on `main`
- At regular intervals (e.g., every 2 weeks)
- Before major deployment

**Step 1: Prepare Release**

```bash
# Ensure main is up to date
git checkout main
git pull origin main

# Run full test suite
pytest tests/ --cov=src --cov-report=html

# Update version number
vim src/__init__.py  # Change __version__ = "1.1.0"

# Update CHANGELOG
vim CHANGELOG.md
```

**Example CHANGELOG.md:**

```markdown
# Changelog

## [1.1.0] - 2026-02-09

### Added
- Stock market scraper for Yahoo Finance
- Real estate price monitoring for SeLoger
- OCR confidence threshold configuration
- Docker deployment support

### Fixed
- OCR confidence calculation bug
- Browser crash in headless mode
- Price parsing for French number format

### Changed
- Improved error handling in automation controller
- Updated dependencies to latest versions
```

**Step 2: Create Release Branch**

```bash
# Create release branch
git checkout -b release/1.1.0

# Commit version bump
git add src/__init__.py CHANGELOG.md
git commit -m "chore: bump version to 1.1.0"

# Push release branch
git push -u origin release/1.1.0
```

**Step 3: Create Pull Request to Production**

1. GitHub: New PR
2. Base: `production` ← Compare: `release/1.1.0`
3. Title: "Release v1.1.0"
4. Description:

```markdown
## Release v1.1.0

### New Features
- Stock market scraper
- Real estate monitoring
- Docker support

### Bug Fixes
- OCR confidence calculation
- Browser stability

### Testing
- [x] All unit tests passing
- [x] Integration tests successful
- [x] Manual smoke testing completed

### Deployment Checklist
- [ ] Documentation updated
- [ ] Docker image built and tested
- [ ] Production environment prepared
```

5. Request approval
6. After approval, merge to production

**Step 4: Tag Release**

```bash
# Checkout production
git checkout production
git pull origin production

# Create annotated tag
git tag -a v1.1.0 -m "Release version 1.1.0

New features:
- Stock market scraper
- Real estate monitoring
- Docker deployment

Bug fixes:
- OCR confidence calculation
- Headless browser stability"

# Push tag
git push origin v1.1.0

# Also create GitHub Release
# GitHub → Releases → "Create a new release"
```

**Step 5: Merge Back to Main**

```bash
# Ensure main has production changes
git checkout main
git merge production
git push origin main
```

---

## Hotfix Workflow

**For critical bugs in production:**

### Step 1: Create Hotfix Branch

```bash
# Start from production (not main!)
git checkout production
git pull origin production

# Create hotfix branch
git checkout -b hotfix/fix-data-loss-bug
```

### Step 2: Fix the Bug

```bash
# Make minimal changes to fix the issue
vim src/data_processor.py

# Test extensively
pytest tests/test_data_processor.py -v

# Commit with clear message
git add src/data_processor.py
git commit -m "hotfix: prevent data loss when export fails

Critical fix: When CSV export failed, processed data was
being discarded. Now data is saved to temp file first.

Fixes #89 (CRITICAL)"
```

### Step 3: Deploy to Production

```bash
# Push hotfix
git push -u origin hotfix/fix-data-loss-bug

# Create PR to production
# Base: production ← Compare: hotfix/fix-data-loss-bug

# After approval, merge immediately
git checkout production
git merge --no-ff hotfix/fix-data-loss-bug
git push origin production

# Tag hotfix
git tag -a v1.1.1 -m "Hotfix v1.1.1 - Fix critical data loss bug"
git push origin v1.1.1
```

### Step 4: Merge Back to Main

```bash
# Ensure fix is in main too
git checkout main
git merge production
git push origin main

# Delete hotfix branch
git branch -d hotfix/fix-data-loss-bug
git push origin --delete hotfix/fix-data-loss-bug
```

---

## Best Practices

### Commit Message Convention

Use **Conventional Commits** format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**

```bash
# Good commits
git commit -m "feat(scraper): add pagination support for real estate listings"
git commit -m "fix(vision): correct OCR confidence threshold calculation"
git commit -m "docs: update installation guide with Docker instructions"
git commit -m "test: add integration tests for stock scraper"

# Bad commits
git commit -m "fixed stuff"
git commit -m "Update scraper.py"
git commit -m "WIP"
```

### Branch Naming Conventions

```
feature/<description>    # New features
fix/<description>        # Bug fixes
hotfix/<description>     # Critical production fixes
refactor/<description>   # Code refactoring
docs/<description>       # Documentation updates
test/<description>       # Test additions/updates
```

**Examples:**
```bash
git checkout -b feature/add-proxy-support
git checkout -b fix/selenium-timeout-error
git checkout -b hotfix/critical-memory-leak
git checkout -b refactor/improve-error-handling
git checkout -b docs/update-api-documentation
git checkout -b test/add-vision-engine-tests
```

### Pull Request Best Practices

**1. Small, Focused PRs**
- One feature/fix per PR
- Easier to review
- Faster to merge

**2. Descriptive Titles**
```
✅ "Add stock market scraper with Yahoo Finance support"
❌ "Update scraper"
```

**3. Complete Descriptions**
- What changed?
- Why was it changed?
- How was it tested?
- Any breaking changes?

**4. Link Issues**
```markdown
Closes #12
Fixes #15
Resolves #23
```

### Code Review Checklist

Before approving a PR:

- [ ] Code follows project style guide
- [ ] Tests are included and passing
- [ ] Documentation is updated
- [ ] No console.log or debug code
- [ ] Error handling is appropriate
- [ ] No security vulnerabilities
- [ ] Performance impact is acceptable

### Git Aliases (Optional)

Add to `~/.gitconfig`:

```ini
[alias]
    # Short status
    st = status -s
    
    # Pretty log
    lg = log --graph --pretty=format:'%Cred%h%Creset -%C(yellow)%d%Creset %s %Cgreen(%cr) %C(bold blue)<%an>%Creset' --abbrev-commit
    
    # Quick commit
    cm = commit -m
    
    # Undo last commit (keep changes)
    undo = reset HEAD~1 --soft
    
    # List branches
    br = branch -v
    
    # Checkout
    co = checkout
    
    # Pull with rebase
    up = pull --rebase
```

---

## Common Workflows Summary

### Adding a Feature

```bash
git checkout main
git pull origin main
git checkout -b feature/my-feature
# ... make changes ...
git add .
git commit -m "feat: add my feature"
git push -u origin feature/my-feature
# Create PR on GitHub: main ← feature/my-feature
```

### Fixing a Bug

```bash
git checkout main
git pull origin main
git checkout -b fix/my-bugfix
# ... make changes ...
git add .
git commit -m "fix: resolve issue with X"
git push -u origin fix/my-bugfix
# Create PR on GitHub: main ← fix/my-bugfix
```

### Creating a Release

```bash
git checkout main
git pull origin main
# Update version in src/__init__.py
git add src/__init__.py CHANGELOG.md
git commit -m "chore: bump version to 1.2.0"
git push origin main
# Create PR: production ← main
# After merge:
git checkout production
git tag -a v1.2.0 -m "Release 1.2.0"
git push origin v1.2.0
```

### Emergency Hotfix

```bash
git checkout production
git pull origin production
git checkout -b hotfix/critical-fix
# ... make minimal fix ...
git add .
git commit -m "hotfix: fix critical issue"
git push -u origin hotfix/critical-fix
# Create PR: production ← hotfix/critical-fix
# After merge to production, also merge to main
```

---

## Troubleshooting

### "Branch Protection" Error

**Problem:** Can't push directly to main/production

**Solution:** Create a feature branch and PR instead

```bash
# Don't do this:
git push origin main  # ❌ Blocked

# Do this instead:
git checkout -b feature/my-change
git push origin feature/my-change
# Then create PR on GitHub
```

### Merge Conflicts

**When merging main into your feature branch:**

```bash
# Update your feature branch with latest main
git checkout feature/my-feature
git fetch origin
git merge origin/main

# If conflicts occur:
# 1. Fix conflicts in affected files
# 2. Remove conflict markers (<<<<<<, ======, >>>>>>)
# 3. Test that code still works
# 4. Stage and commit

git add .
git commit -m "chore: resolve merge conflicts with main"
git push origin feature/my-feature
```

### Accidentally Committed to Main

**Solution: Move commits to a feature branch**

```bash
# Create branch from current state
git branch feature/my-feature

# Reset main to remote state
git reset --hard origin/main

# Switch to feature branch
git checkout feature/my-feature

# Push feature branch
git push -u origin feature/my-feature
```

---

## Continuous Integration (GitHub Actions)

**Example `.github/workflows/ci.yml`:**

```yaml
name: CI

on:
  push:
    branches: [ main, production ]
  pull_request:
    branches: [ main, production ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        sudo apt-get install tesseract-ocr
    
    - name: Run tests
      run: pytest tests/ --cov=src --cov-report=xml
    
    - name: Lint code
      run: |
        flake8 src/ tests/
        black --check src/ tests/
```

---

**Questions?** See [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) or open an issue on GitHub!
