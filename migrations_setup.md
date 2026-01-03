# Flask-Migrate Setup Instructions

## Initial Setup (First Time)

1. **Initialize migrations repository:**
   ```bash
   flask db init
   ```
   Or if using Pipenv:
   ```bash
   pipenv run flask db init
   ```

2. **Create initial migration:**
   ```bash
   flask db migrate -m "Initial migration"
   ```
   Or if using Pipenv:
   ```bash
   pipenv run flask db migrate -m "Initial migration"
   ```

3. **Apply the migration:**
   ```bash
   flask db upgrade
   ```
   Or if using Pipenv:
   ```bash
   pipenv run flask db upgrade
   ```

## Making Changes to Models

After modifying `models.py`:

1. **Create a new migration:**
   ```bash
   flask db migrate -m "Description of changes"
   ```

2. **Review the migration file** in `migrations/versions/` to ensure it's correct

3. **Apply the migration:**
   ```bash
   flask db upgrade
   ```

## Other Useful Commands

- **View current database revision:**
  ```bash
  flask db current
  ```

- **View migration history:**
  ```bash
  flask db history
  ```

- **Downgrade one revision:**
  ```bash
  flask db downgrade
  ```

- **Downgrade to specific revision:**
  ```bash
  flask db downgrade <revision_id>
  ```

## Quick Setup Script

You can also use the provided `init_db.py` script:
```bash
python init_db.py
```
Then run:
```bash
flask db upgrade
```

