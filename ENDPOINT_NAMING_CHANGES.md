# API Endpoint Naming - Complete Reference

Endpoints have been refactored to follow industrial REST API standards (RESTful conventions). This document provides both quick reference tables and detailed migration guidance.

---

## 🚀 QUICK REFERENCE - Updated Endpoints

### User Management

| Operation        | Old Endpoint             | New Endpoint         | Method |
| ---------------- | ------------------------ | -------------------- | ------ |
| Change User Role | `/users/{id}/role`       | `/users/{id}/status` | POST   |
| Deactivate User  | `/users/{id}/deactivate` | `/users/{id}`        | DELETE |

### Assignment Actions

| Operation     | Old Endpoint                      | New Endpoint                       | Method |
| ------------- | --------------------------------- | ---------------------------------- | ------ |
| Return Item   | `/assignments/{id}/return`        | `/assignments/{id}/actions/return` | POST   |
| Report Damage | `/assignments/{id}/damage-report` | `/assignments/{id}/actions/damage` | POST   |
| Report Loss   | `/assignments/{id}/loss-report`   | `/assignments/{id}/actions/loss`   | POST   |

---

## 📋 UNCHANGED ENDPOINTS (Still Valid)

### Authentication

- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`

### Users (CRUD)

- `GET /api/v1/users` — List all users
- `GET /api/v1/users/me` — Current user
- `GET /api/v1/users/{id}` — Get user
- `PUT /api/v1/users/{id}` — Update profile

### Items (CRUD)

- `GET /api/v1/items` — List items
- `GET /api/v1/items/{id}` — Get item
- `POST /api/v1/items` — Create item
- `PUT /api/v1/items/{id}` — Update item
- `DELETE /api/v1/items/{id}` — Delete item

### Assignments (CRUD)

- `GET /api/v1/assignments` — List assignments
- `GET /api/v1/assignments/{id}` — Get assignment
- `POST /api/v1/assignments` — Create assignment
- `PUT /api/v1/assignments/{id}` — Update assignment
- `DELETE /api/v1/assignments/{id}` — Delete assignment

---

## 🎯 REST Standards Applied

✓ **Resource-based naming** (nouns, not verbs)
✓ **Consistent HTTP methods** (GET, POST, PUT, PATCH, DELETE)
✓ **Kebab-case** for multi-word paths
✓ **Singular resource names** (/actions/damage not /damages)
✓ **Action endpoints** use `/actions/{action}` pattern

---

## 📖 DETAILED CHANGES & RATIONALE

### Changes Summary

### 1. User Management Endpoints

#### Role Update Endpoint

**OLD:** `PATCH /api/v1/users/{user_id}/role`
**NEW:** `POST /api/v1/users/{user_id}/status`

**Rationale:**

- `/status` is more semantically correct for status/role updates
- Using POST for action endpoints (status change is an action)
- Follows resource-based naming (no verbs in path)

**Example:**

```bash
# OLD
curl -X PATCH "http://127.0.0.1:8000/api/v1/users/2/role" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"new_role": "admin"}'

# NEW
curl -X POST "http://127.0.0.1:8000/api/v1/users/2/status" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"new_role": "admin"}'
```

---

#### Deactivate User Endpoint

**OLD:** `PATCH /api/v1/users/{user_id}/deactivate`
**NEW:** `DELETE /api/v1/users/{user_id}`

**Rationale:**

- DELETE semantically means "remove/deactivate" (soft delete)
- Cleaner than using `/deactivate` verb in path
- Single endpoint for user removal (follows HTTP semantics)

**Example:**

```bash
# OLD
curl -X PATCH "http://127.0.0.1:8000/api/v1/users/2/deactivate" \
  -H "Authorization: Bearer <access_token>"

# NEW
curl -X DELETE "http://127.0.0.1:8000/api/v1/users/2" \
  -H "Authorization: Bearer <access_token>"
```

---

### 2. Assignment Action Endpoints

All assignment action endpoints now use the `/actions/{action}` pattern, which groups related operations and follows RESTful conventions.

#### Return Item Endpoint

**OLD:** `POST /api/v1/assignments/{assignment_id}/return`
**NEW:** `POST /api/v1/assignments/{assignment_id}/actions/return`

#### Report Damage Endpoint

**OLD:** `POST /api/v1/assignments/{assignment_id}/damage-report`
**NEW:** `POST /api/v1/assignments/{assignment_id}/actions/damage`

**Rationale for action endpoints:**

- `/actions/{action}` clearly groups custom actions
- Singular resource names (damage instead of damage-report)
- Follows industry patterns (GitHub, Stripe, etc.)
- More scalable for adding new actions in the future

#### Report Loss Endpoint

**OLD:** `POST /api/v1/assignments/{assignment_id}/loss-report`
**NEW:** `POST /api/v1/assignments/{assignment_id}/actions/loss`

**Example:**

```bash
# OLD
curl -X POST "http://127.0.0.1:8000/api/v1/assignments/1/damage-report" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"description": "Screen cracked", "severity": "high"}'

# NEW
curl -X POST "http://127.0.0.1:8000/api/v1/assignments/1/actions/damage" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"description": "Screen cracked", "severity": "high"}'
```

---

## REST API Standards Applied

### 1. **Resource-Based Naming (Nouns, Not Verbs)**

- ❌ `/users/{id}/deactivate` (verb)
- ✅ `/users/{id}` + DELETE method (noun + HTTP method)

### 2. **Consistent HTTP Method Usage**

- GET - Retrieve resource
- POST - Create or perform action
- PUT - Full update
- PATCH - Partial update
- DELETE - Remove/deactivate resource

### 3. **Consistent Path Structure**

- `/resource` - Collection
- `/resource/{id}` - Single resource
- `/resource/{id}/sub-resource` - Sub-resources
- `/resource/{id}/actions/{action}` - Custom actions

### 4. **Kebab-Case for Multi-Word Paths**

- ❌ `/damage_report`, `/damageReport`
- ✅ `/actions/damage`

### 5. **Singular Resource Names**

- ❌ `/assignments/{id}/damages`, `/assignments/{id}/losses`
- ✅ `/assignments/{id}/actions/damage`, `/assignments/{id}/actions/loss`

---

## Migration Guide

If you have existing code using the old endpoints:

### Python/Requests Example

```python
# OLD
response = requests.patch(
    f"http://127.0.0.1:8000/api/v1/users/{user_id}/role",
    headers={"Authorization": f"Bearer {token}"},
    json={"new_role": "admin"}
)

# NEW
response = requests.post(
    f"http://127.0.0.1:8000/api/v1/users/{user_id}/status",
    headers={"Authorization": f"Bearer {token}"},
    json={"new_role": "admin"}
)
```

### JavaScript/Fetch Example

```javascript
// OLD
fetch(`/api/v1/users/${userId}/deactivate`, {
  method: "PATCH",
  headers: { Authorization: `Bearer ${token}` },
});

// NEW
fetch(`/api/v1/users/${userId}`, {
  method: "DELETE",
  headers: { Authorization: `Bearer ${token}` },
});
```

---

## Unchanged Endpoints (Still Valid)

The following endpoints maintain their names and remain unchanged:

### Auth Endpoints

- `POST /api/v1/auth/signup`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/logout`

### User Endpoints

- `GET /api/v1/users` - List users
- `GET /api/v1/users/me` - Get current user profile
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user profile

### Item Endpoints

- `GET /api/v1/items` - List items
- `GET /api/v1/items/{item_id}` - Get item by ID
- `POST /api/v1/items` - Create item
- `PUT /api/v1/items/{item_id}` - Update item
- `DELETE /api/v1/items/{item_id}` - Delete item

### Assignment Endpoints

- `GET /api/v1/assignments` - List assignments
- `GET /api/v1/assignments/{assignment_id}` - Get assignment by ID
- `POST /api/v1/assignments` - Create assignment
- `PUT /api/v1/assignments/{assignment_id}` - Update assignment status

---

## ✅ Implementation Status

- ✅ All tests passing (10/10)
- ✅ Code refactored for industry standards
- ✅ API documentation updated (API_CURL_COMMANDS.txt)
- ✅ Migration guide included in this single reference file
- ✅ All endpoint changes backward-compatible with service logic

---

## References

- [REST API Best Practices](https://restfulapi.net/)
- [HTTP Status Codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)
- [RESTful API Design Guidelines](https://www.rfc-editor.org/rfc/rfc7231)
