# GoAdventure Permissions

This is the application permission cheat sheet. It documents the current code,
not desired future behavior.

Primary source of truth:

- Runtime policy: `backend/userauths/permissions.py`
- DRF adapter: `backend/aoms/permissions.py`
- Default groups: `backend/myapp/management/commands/create_default_groups.py`
- Custom permission definitions: `backend/userauths/migrations/0020_group_permission_options.py`
- Frontend payload helper: `trip-quote/src/utils/permissions.js`

Normal users get access from Django `user_permissions` and `groups`. The legacy
`roles` and `aoms_roles` fields are kept for display/identity compatibility and
are not the source of access decisions.

`is_superuser=True` bypasses Quote, AOMS, and Django admin permission checks.

## 1. Permission Shapes

Quote custom codenames:

```text
quote_{action}_{scope}
```

AOMS scoped codenames:

```text
aoms_{resource}_{action}_{scope}
```

AOMS global codenames:

```text
aoms_{resource}_{action}
```

Actions:

| Action | API methods | Django admin action |
|---|---|---|
| `view` | `GET`, `HEAD`, `OPTIONS` | `view` |
| `modify` | `POST`, `PUT`, `PATCH` | `add`, `change` |
| `delete` | `DELETE` | `delete` |

Scope order:

```text
none < own < company < all
```

View checks are intentionally broad: for both Quote and AOMS, a `view` check
looks at `view`, `modify`, and `delete` grants. A user with modify/delete scope
can therefore view the same scope even if the matching view codename is absent.

JWTs include a baked `permissions` payload at login. After permission or group
changes, users need a new token or `GET /api/v1/user/permissions/` to see the
new payload. Backend authorization still checks the database permissions at
request time.

## 2. Quote Policy

Quote codenames:

| Codename family | Meaning |
|---|---|
| `quote_view_{own,company,all}` | List/detail quotes in scope |
| `quote_modify_{own,company,all}` | Create/update quotes in scope |
| `quote_delete_{own,company,all}` | Delete quotes in scope |

Quote row scope:

| Scope | Row rule |
|---|---|
| `own` | `Quote.staff_email` case-insensitively equals `user.email` |
| `company` | `Quote.company_id == user.company_id` |
| `all` | No row filter |

Quote edge rules:

- Unauthenticated users get no quote scope.
- Superusers get `all` for every quote action.
- Quote create requires a non-empty modify scope. `own` and `company` create
  also require `user.company_id`; `all` create does not.
- For non quote-admin users, create/update forces `company` to `user.company_id`.
- `own` modify users cannot set quote status to `converted`.
- A quote in `expired` status cannot be moved to another status unless the new
  or existing `start_date` is in the future.
- Public quote management endpoints use `can_change_quote`, so the user must
  have modify access to that quote.
- Public quote viewing is unauthenticated but requires the correct
  `{quote_id}/{public_hash}`, active public access, unexpired public access, and
  rate limit allowance. The public endpoint returns `404` for hash/active/expiry
  failures.

## 3. AOMS Custom Permissions

Only two AOMS resources have scoped codenames:

| Resource | Scoped codenames |
|---|---|
| `booking` | `aoms_booking_{view,modify,delete}_{own,company,all}` |
| `trip` | `aoms_trip_{view,modify,delete}_{own,company,all}` |

All other AOMS custom permissions are global:

| Resource | Global codenames |
|---|---|
| `dashboard` | `aoms_dashboard_view` |
| `transaction` | `aoms_transaction_{view,modify,delete}` |
| `account` | `aoms_account_{view,modify,delete}` |
| `internal_transfer` | `aoms_internal_transfer_{view,modify,delete}` |
| `master_data` | `aoms_master_data_{view,modify,delete}` |
| `audit` | `aoms_audit_view` |

No scoped codenames exist for `passenger`, `cost_estimate`, `transaction`,
`voucher`, or `audit`.

Counts:

| Area | Count |
|---|---:|
| Quote custom permissions | 9 |
| AOMS custom permissions | 32 |
| Django admin view permissions in default groups | 2 |
| GoAdventure Super Operator grants | 43 |

## 4. AOMS Scope Anchors

Booking scope:

| Scope | Row rule |
|---|---|
| `own` | `Booking.sales_rep_id == user.id` OR source `Quote.staff_email == user.email` |
| `company` | source `Quote.company_id == user.company_id` OR no-quote/order booking `Booking.sales_rep.company_id == user.company_id` |
| `all` | No row filter |

Trip scope:

| Scope | Row rule |
|---|---|
| `own` | `Trip.ops_rep_id == user.id` OR an attached booking has `sales_rep_id == user.id` OR an attached booking source quote has `staff_email == user.email` |
| `company` | `Trip.ops_rep.company_id == user.company_id` OR an attached booking source quote has `company_id == user.company_id` OR an attached no-quote/order booking has `sales_rep.company_id == user.company_id` |
| `all` | No row filter |

Booking/trip edge cases:

- Manual or order bookings with no `quote_id` can match `own` through
  `Booking.sales_rep_id`.
- Manual or order bookings with no `quote_id` can match `company` through
  `Booking.sales_rep.company_id`. There is still no booking company foreign key;
  company scope is sourced from the assigned user.
- A trip with no attached bookings can match `own` through `Trip.ops_rep_id`.
- A trip with no attached bookings can match `company` through
  `Trip.ops_rep.company_id`.
- `own` trip scope can include trips where the user is not `ops_rep` but has an
  attached booking by booking sales rep/source quote.
- `company` trip scope can include trips where `ops_rep` belongs to the user's
  company, or where an attached booking resolves to the user's company through
  source quote or no-quote/order booking sales rep.

## 5. AOMS Inheritance

Child resources inherit from `booking` or `trip`; they do not own scoped
codenames.

| Resource/API area | Permission source |
|---|---|
| Booking list/detail/create/update/delete | `booking` scope |
| Booking quote import/list | `booking modify` scope against the source quote |
| Booking-linked inflow transactions | `booking` scope |
| Booking installments | `booking` scope plus `transaction_type='Inflow'` and `is_installment=True` |
| Trip list/detail/create/update/delete | `trip` scope |
| Trip booking add/remove from trip endpoint | `trip` object access plus `booking PATCH` scope for every booking id |
| Standalone passenger endpoints | `trip` scope through `Passenger.booking.trip` |
| Trip passenger list endpoint | `trip` scope through `Passenger.booking.trip` |
| Cost estimates | `trip` scope through `CostEstimate.trip` |
| Cost-estimate transactions | `trip` scope, outflow only |
| Vouchers | `trip` scope through `Voucher.trip` or `Voucher.cost_estimate.trip` |
| Trip/cost-estimate outflow transactions | `trip` scope |
| Standalone transactions | global `aoms_transaction_modify` |
| Transaction delete | global `aoms_transaction_delete` only |
| Dashboard metrics | `aoms_dashboard_view` plus scoped booking/trip/transaction querysets inside the metric calculations |
| Audit logs | global `aoms_audit_view`, or filtered records derived from visible booking/trip/transaction/voucher rows |

Endpoint behavior to know:

- Assigning one booking to a trip starts from the booking page/action. The API
  first checks that the user can edit that booking. After that, it accepts the
  supplied `trip_id`; it does not separately check whether the user could edit
  that target trip.
- Adding or removing bookings from a trip starts from the trip page/action. The
  API first checks that the user can edit that trip. It then checks that every
  supplied booking id is also editable by the same user.
- Creating a full booking can include passenger data in the same request. Those
  passengers are created as part of the authorized booking create flow; they do
  not need a separate passenger permission check in that endpoint.
- Creating, updating, or deleting passengers through the standalone passenger
  API is stricter. The passenger's booking must already be attached to a trip
  that the user can edit/delete. For normal users, passenger writes fail when
  the booking has no trip yet.

## 6. AOMS Transactions

Transaction visibility:

| User permission | Visible transactions |
|---|---|
| `booking view/modify/delete` scope | Matching booking-linked `Inflow` transactions |
| `trip view/modify/delete` scope | Matching `Outflow` transactions linked by `trip` or `cost_estimate.trip` |
| global `aoms_transaction_view` | All transactions |
| superuser | All transactions |

Transaction create:

| Payload shape | Required permission |
|---|---|
| `transaction_type='Inflow'` with `booking` | booking `PATCH` access to that booking, or global transaction modify |
| `transaction_type='Outflow'` with `cost_estimate` | cost estimate `PATCH` access inherited from trip, or global transaction modify |
| `transaction_type='Outflow'` with `trip` | trip `PATCH` access, or global transaction modify |
| `transaction_type='Outflow'` with `booking` | the booking must have a trip, and the user needs trip `PATCH` access to that trip, or global transaction modify |
| no booking/trip/cost estimate | global transaction modify |

Transaction edit:

- `PAID` and `RECONCILED` transactions are frozen for everyone, including
  superusers and AOMS admins. Corrections must be represented by a new reversal
  or adjustment transaction.
- Once `approver_id` is set, only users who can mark transactions paid can edit
  the transaction.
- Non-Accounts users can only set status to `PENDING` or `SENT_FOR_APPROVAL`.
- Manual `approver` or `approved_on` writes are rejected unless the user is
  AOMS admin or superuser.
- A transaction in `PAID` or `RECONCILED` status must have `account_details`.
- Token installment identity is protected: an installment with
  `is_installment=True` and `installment_sequence=1` cannot be demoted by
  changing those identity fields.
- Updating or deleting an internal-transfer ledger leg through the transaction
  API is blocked by the transaction viewset guard.

Approve / mark paid:

- Requires global transaction modify plus global account modify.
- Default groups with this capability: Accounts Staff, Accounts Admin, AOMS
  Admin, and superuser.
- When a transaction is moved to `PAID` or `RECONCILED` by a user with this
  capability, the serializer stamps `approver` and `approved_on` if missing.

Transaction delete:

- Only global `aoms_transaction_delete` grants delete.
- Booking/trip delete scope does not grant transaction delete.
- Settled transactions and internal-transfer ledger legs still cannot be
  deleted.

## 7. Cost Estimates, Vouchers, and Accounts

Cost estimates:

- Cost estimate access inherits trip scope.
- Create/update validates that the selected `trip` is writable by the user.
- Creating a cost estimate can automatically create pending outflow
  transactions.
- Updating estimate amounts syncs pending outflow transactions only; paid or
  reconciled transactions are not rewritten.
- Locked cost estimate modification is blocked unless
  `aoms_user_can_override_cost_estimate_lock` passes. That requires superuser or
  delete access to the inherited cost-estimate/trip scope, and the model's
  `can_be_modified_by_admin` must also pass.

Vouchers:

- Vouchers inherit trip scope through `trip` or `cost_estimate.trip`.
- Vouchers are issued automatically from approved outflow transactions for
  voucher-eligible vendor categories.
- There is no general manual voucher issue endpoint.
- The voucher viewset allows list/detail GET plus dedicated `cancel` and
  `details` actions.

Accounts:

- `account`, `internal_transfer`, and `master_data` permissions are global.
- There is no row scope for bank accounts, account balances, internal transfers,
  vendors, vendor accounts, vendor categories, room sharing, travel types,
  transport modes, onward travel, or return travel.
- Account balances use approved/settled transaction logic from the account
  dashboard code; Sales/Ops may save transaction status changes, but balances do
  not move without Accounts approval.

## 8. Audit Logs

Audit rules:

- `aoms_audit_view` is global audit access.
- AOMS Admin and superuser get all audit logs.
- Users without `aoms_audit_view` can still reach filtered audit data when they
  have booking or trip view access. The audit queryset is built from scoped
  Booking, Trip, CostEstimate, Transaction, and Voucher records visible to the
  user.
- Booking-only users get booking audit rows and matching booking inflow
  transaction audit rows.
- Trip users get trip audit rows plus matching cost estimate, outflow
  transaction, and voucher audit rows where those records are visible through
  trip scope. Passenger record ids are not added by the current audit queryset.
- Master-data audit tables are listed in the viewset, but the current
  `_allowed_audit_query` only adds booking/trip/cost-estimate/transaction/voucher
  record ids for non-admin users.

## 9. Frontend Payload

The frontend does not decide authorization. It reads the backend-generated
payload from the JWT/user-permissions endpoint and uses it to show or hide UI.

Important payload fields:

| Frontend flag | Backend source |
|---|---|
| `canViewBooking`, `canCreateBooking`, `canEditBooking`, `canDeleteBooking` | `booking` permissions |
| `canViewTrip`, `canCreateTrip`, `canEditTrip`, `canDeleteTrip` | `trip` permissions |
| `canViewPassenger`, `canCreatePassenger`, `canEditPassenger`, `canDeletePassenger` | passenger inheritance from trip |
| `canViewCostEstimate`, `canCreateCostEstimate`, `canEditCostEstimate`, `canDeleteCostEstimate` | cost-estimate inheritance from trip |
| `canViewTransaction` | inherited transaction view or global transaction view |
| `canCreateTransaction` | global transaction modify, booking modify, or trip modify |
| `canCreateStandaloneTransaction` | global transaction modify only |
| `canEditTransaction(txn)` | type-aware helper: inflow uses booking transaction edit; outflow uses trip transaction edit; approved transactions require mark-paid capability |
| `canDeleteSpecificTransaction(txn)` | global transaction delete and not settled |
| `canMarkAsPaid` | global transaction modify plus global account modify |
| `canViewVoucher`, `canManageVoucher` | voucher inheritance from trip |
| `scopes` | computed scopes for payload resources; useful for UI context, not a replacement for backend checks |

Route guard highlights:

- `/aoms/createtransaction` requires `canCreateStandaloneTransaction`.
- Booking/trip detail routes require the matching view flag, but row-level
  access still comes from the API queryset/object permission.
- Voucher routes require `canViewVoucher`.
- AOMS home is visible when any of dashboard, booking, trip, transaction,
  internal transfer, voucher, or account view is available.

## 10. Default Groups

| Group | Direct grants |
|---|---|
| Quote Staff | `quote_view_own`, `quote_modify_own` |
| Quote Company Admin | `quote_view_company`, `quote_modify_company`, `quote_delete_company` |
| Quote Admin | `quote_view_all`, `quote_modify_all`, `quote_delete_all`, Django `auth.view_group`, `userauths.view_user` |
| Sales Staff | booking `own` view+modify, account view, master data view |
| Sales Admin | booking `all` view+modify+delete, account view, master data view |
| Operations Staff | trip `own` view+modify, account view, master data view |
| Operations Admin | trip `all` view+modify+delete, account view, master data view |
| Accounts Staff | dashboard view, global transaction view+modify, account view+modify, internal transfer view+modify, master data view |
| Accounts Admin | Accounts Staff plus global transaction delete, account delete, internal transfer delete |
| AOMS Admin | all 32 AOMS codenames |
| GoAdventure Super Operator | all quote + all AOMS + Django `auth.view_group`, `userauths.view_user` |

Capability summary for default AOMS groups:

| Group | Booking | Booking inflow txn | Trip | Passenger | CostEst | Trip outflow txn | Voucher | Account | Transfer | Audit |
|---|---|---|---|---|---|---|---|---|---|---|
| Sales Staff | own VM | own VM | - | - | - | - | - | V | - | booking-filtered V |
| Sales Admin | all VMD | all VM | - | - | - | - | - | V | - | booking-filtered V |
| Operations Staff | - | - | own VM | own VM | own VM | own VM | own VM | V | - | trip-filtered V |
| Operations Admin | - | - | all VMD | all VM | all VM | all VM | all VM | V | - | trip-filtered V |
| Accounts Staff | - | all VM | - | - | - | all VM | - | VM | VM | - |
| Accounts Admin | - | all VMD | - | - | - | all VMD | - | VMD | VMD | - |
| AOMS Admin | all VMD | all VMD | all VMD | all VMD | all VMD | all VMD | all VMD | VMD | VMD | all V |
| Superuser | all VMD | all VMD | all VMD | all VMD | all VMD | all VMD | all VMD | VMD | VMD | all V |

`V` = view, `M` = create/edit, `D` = delete.

## 11. Django Admin and User Lookup

Django admin:

- `PermissionBasedAdminMixin` checks superuser first.
- AOMS admin models map model actions to the same AOMS resources through
  `aoms_has_model_permission`.
- Quote admin uses quote helpers for Quote rows and quote-admin status for other
  myapp write access.
- Some myapp reference models use `ReadOnlyAdminMixin`; non-superuser access is
  read-only.

User lookup endpoint:

- Quote admin can list all users.
- Any user with AOMS custom permissions, including AOMS Admin, can list users
  who have AOMS custom permissions.
- Users with a company can list users in their own company.
- Other users only see themselves.

## 12. Operations

After changing custom permission definitions, run migrations and sync groups:

```bash
python manage.py migrate
python manage.py create_default_groups
```

To move existing production users from legacy `roles` / `aoms_roles` values to
the new group-based permissions, run the migration command first as a dry-run:

```bash
python manage.py migrate_legacy_user_permissions
```

Review the printed `DRY-RUN` rows. Then apply:

```bash
python manage.py migrate_legacy_user_permissions --apply
```

After verifying users have the expected groups, the legacy display fields can be
blanked in the same command:

```bash
python manage.py migrate_legacy_user_permissions --apply --clear-legacy-fields
```

For a single user, add `--email user@example.com`. Users need to log in again,
or refresh from `GET /api/v1/user/permissions/`, to see a fresh frontend
permissions payload.

When AOMS is enabled, audit DB migrations are also required:

```bash
python manage.py migrate --database=audit_db
```

Do not add a new AOMS permission class for a new AOMS viewset. Add the viewset
basename to `AOMS_BASENAME_TO_RESOURCE`, make sure the model maps through
`AOMS_MODEL_TO_RESOURCE` if admin uses it, and route access through
`AOMSPermission`.
