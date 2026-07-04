# Legacy Permission Migration

Use this when moving production users from the old `roles` / `aoms_roles`
fields to the new Django group-based permissions.

## What Changes

The runtime permission source is now Django `groups` / `user_permissions`.
The legacy `roles` and `aoms_roles` fields are kept only for display and
compatibility.

## Legacy Mapping

Quote roles:

| Legacy field | Legacy value | New group |
|---|---|---|
| `roles` | `admin` | `Quote Admin` |
| `roles` | `admin2` | `Quote Company Admin` |
| `roles` | `staff` | `Quote Staff` |

AOMS roles:

| Legacy field | Legacy value | New group |
|---|---|---|
| `aoms_roles` | `sales_staff` | `Sales Staff` |
| `aoms_roles` | `sales_admin` | `Sales Admin` |
| `aoms_roles` | `ops_staff` | `Operations Staff` |
| `aoms_roles` | `ops_admin` | `Operations Admin` |
| `aoms_roles` | `acc_staff` | `Accounts Staff` |
| `aoms_roles` | `acc_admin` | `Accounts Admin` |
| `aoms_roles` | `aoms_admin` | `AOMS Admin` |

## Before Running

Deploy the code that includes:

- `backend/myapp/management/commands/create_default_groups.py`
- `backend/userauths/management/commands/migrate_legacy_user_permissions.py`
- `backend/userauths/permissions.py`

Check that company-scoped users have the correct `company_id` assigned. Company
scope depends on `user.company_id`.

## Production Commands

Run these from the backend container or pod.

First apply migrations and sync the default groups:

```bash
python manage.py migrate
python manage.py create_default_groups
```

Run a dry-run. This prints what would change and writes nothing:

```bash
python manage.py migrate_legacy_user_permissions
```

Review every `DRY-RUN` row. If the mapping is correct, apply it:

```bash
python manage.py migrate_legacy_user_permissions --apply
```

For one user only:

```bash
python manage.py migrate_legacy_user_permissions --email user@example.com
python manage.py migrate_legacy_user_permissions --apply --email user@example.com
```

After verifying users have the expected groups, optionally clear the old display
fields:

```bash
python manage.py migrate_legacy_user_permissions --apply --clear-legacy-fields
```

Do not use `--clear-legacy-fields` until the group assignments have been
verified.

## After Running

Users need a fresh permissions payload. They can either log in again or the
frontend can refresh permissions from:

```text
GET /api/v1/user/permissions/
```

Backend authorization checks the database on every request, so the new groups
take effect server-side immediately after assignment.

## Rollback Note

The migration command only adds groups unless `--clear-legacy-fields` is used.
If the wrong groups are assigned, remove those groups from the affected users in
Django admin or with a one-off management shell command, then rerun the dry-run
and apply again.
