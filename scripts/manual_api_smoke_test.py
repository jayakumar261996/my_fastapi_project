"""Manual smoke test for the running FastAPI application.

This script is intentionally separate from the pytest suite and is meant to be
run only when the API server is already running locally.
"""

import json

import requests

BASE_URL = "http://localhost:8000"


def print_section(title: str) -> None:
    """Print a readable section divider for console output."""
    print(f"\n{'=' * 60}")
    print(f"  {title}")
    print(f"{'=' * 60}\n")


def call_endpoint(method: str, endpoint: str, data=None, headers=None):
    """Call one API endpoint and return the HTTP status and parsed JSON/text."""
    url = f"{BASE_URL}{endpoint}"

    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers)
        elif method == "PUT":
            response = requests.put(url, json=data, headers=headers)
        elif method == "PATCH":
            response = requests.patch(url, json=data, headers=headers)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")

        print(f"{method} {endpoint}")
        print(f"Status: {response.status_code}")

        try:
            payload = response.json()
            print(f"Response: {json.dumps(payload, indent=2)}")
            return response.status_code, payload
        except ValueError:
            print(f"Response: {response.text}")
            return response.status_code, response.text
    except Exception as exc:  # pragma: no cover - manual smoke script
        print(f"ERROR: {exc}")
        return None, None


def run_smoke_test() -> None:
    """Exercise the main authentication, user, item, and assignment flows."""
    print_section("1. HEALTH CHECK")
    call_endpoint("GET", "/")

    print_section("2. SIGNUP - FIRST USER (SUPERADMIN)")
    signup_data1 = {
        "username": "superadmin_user",
        "email": "superadmin@test.com",
        "password": "SecurePass123!",
    }
    status, user1 = call_endpoint("POST", "/api/v1/auth/signup", signup_data1)
    user1_id = user1.get("id") if isinstance(user1, dict) else None

    print_section("3. SIGNUP - SECOND USER (REGULAR USER)")
    signup_data2 = {
        "username": "regular_user",
        "email": "user@test.com",
        "password": "SecurePass123!",
    }
    status, user2 = call_endpoint("POST", "/api/v1/auth/signup", signup_data2)
    user2_id = user2.get("id") if isinstance(user2, dict) else None

    print_section("4. SIGNUP - THIRD USER (FOR ADMIN ROLE)")
    signup_data3 = {
        "username": "admin_user",
        "email": "admin@test.com",
        "password": "SecurePass123!",
    }
    status, user3 = call_endpoint("POST", "/api/v1/auth/signup", signup_data3)
    user3_id = user3.get("id") if isinstance(user3, dict) else None

    print_section("5. LOGIN - SUPERADMIN USER")
    login_data1 = {"username": "superadmin_user", "password": "SecurePass123!"}
    status, token1_resp = call_endpoint(
        "POST", "/api/v1/auth/login", login_data1)
    token1 = token1_resp.get("access_token") if isinstance(
        token1_resp, dict) else None

    print_section("6. LOGIN - REGULAR USER")
    login_data2 = {"username": "regular_user", "password": "SecurePass123!"}
    status, token2_resp = call_endpoint(
        "POST", "/api/v1/auth/login", login_data2)
    token2 = token2_resp.get("access_token") if isinstance(
        token2_resp, dict) else None

    print_section("7. GET CURRENT USER PROFILE (SUPERADMIN)")
    headers1 = {"Authorization": f"Bearer {token1}"}
    call_endpoint("GET", "/api/v1/auth/me", headers=headers1)

    print_section("8. GET CURRENT USER PROFILE (REGULAR USER)")
    headers2 = {"Authorization": f"Bearer {token2}"}
    call_endpoint("GET", "/api/v1/auth/me", headers=headers2)

    print_section("9. CHANGE USER ROLE TO ADMIN (SUPERADMIN -> ADMIN)")
    role_data = {"new_role": "admin"}
    call_endpoint(
        "PATCH", f"/api/v1/users/{user3_id}/role", role_data, headers1)

    print_section("10. LOGIN - ADMIN USER (AFTER ROLE CHANGE)")
    login_data3 = {"username": "admin_user", "password": "SecurePass123!"}
    status, token3_resp = call_endpoint(
        "POST", "/api/v1/auth/login", login_data3)
    token3 = token3_resp.get("access_token") if isinstance(
        token3_resp, dict) else None
    headers3 = {"Authorization": f"Bearer {token3}"}

    print_section("11. LIST USERS (ADMIN)")
    call_endpoint("GET", "/api/v1/users?skip=0&limit=10", headers=headers3)

    print_section("12. CREATE ITEM (ADMIN)")
    item_data = {
        "name": "Laptop Computer",
        "category": "laptop",
        "description": "Dell Latitude 5430 Laptop",
        "asset_tag": "ASSET-001",
        "purchase_date": "2024-01-15",
        "purchase_cost": 1200.00,
        "condition": "good",
    }
    status, item1 = call_endpoint(
        "POST", "/api/v1/items", item_data, headers=headers3)
    item1_id = item1.get("id") if isinstance(item1, dict) else None

    print_section("13. CREATE SECOND ITEM (ADMIN)")
    item_data2 = {
        "name": "Desk Chair",
        "category": "other",
        "description": "Ergonomic office chair",
        "asset_tag": "ASSET-002",
        "purchase_date": "2024-02-20",
        "purchase_cost": 350.00,
        "condition": "good",
    }
    status, item2 = call_endpoint(
        "POST", "/api/v1/items", item_data2, headers=headers3)
    item2_id = item2.get("id") if isinstance(item2, dict) else None

    print_section("14. LIST ITEMS (ADMIN)")
    call_endpoint("GET", "/api/v1/items?skip=0&limit=10", headers=headers3)

    print_section("15. LIST ITEMS (REGULAR USER)")
    call_endpoint("GET", "/api/v1/items?skip=0&limit=10", headers=headers2)

    print_section("16. CREATE ASSIGNMENT (ADMIN)")
    assignment_data = {
        "item_id": item1_id,
        "assigned_to_user_id": user2_id,
        "notes": "Issued for business use",
    }
    status, assignment1 = call_endpoint(
        "POST", "/api/v1/assignments", assignment_data, headers=headers3
    )
    assignment1_id = assignment1.get(
        "id") if isinstance(assignment1, dict) else None

    print_section("17. LIST ITEMS AGAIN (REGULAR USER - AFTER ASSIGNMENT)")
    call_endpoint("GET", "/api/v1/items?skip=0&limit=10", headers=headers2)

    print_section("18. GET ASSIGNMENT DETAIL")
    call_endpoint(
        "GET", f"/api/v1/assignments/{assignment1_id}", headers=headers3)

    print_section("19. RETURN ITEM (UPDATE ASSIGNMENT STATUS)")
    call_endpoint(
        "POST", f"/api/v1/assignments/{assignment1_id}/return", {}, headers=headers3)

    print_section("20. CREATE ASSIGNMENT AND REPORT DAMAGE")
    assignment_data2 = {
        "item_id": item2_id,
        "assigned_to_user_id": user2_id,
        "notes": "Chair for office",
    }
    status, assignment2 = call_endpoint(
        "POST", "/api/v1/assignments", assignment_data2, headers=headers3
    )
    assignment2_id = assignment2.get(
        "id") if isinstance(assignment2, dict) else None

    print_section("21. REPORT DAMAGE")
    damage_data = {"severity": "medium", "description": "Seat has tear"}
    call_endpoint(
        "POST",
        f"/api/v1/assignments/{assignment2_id}/damage-report",
        damage_data,
        headers=headers3,
    )

    print_section("TESTING COMPLETE")
    print("\nTest Summary:")
    print(f"  Superadmin User ID: {user1_id}")
    print(f"  Regular User ID: {user2_id}")
    print(f"  Admin User ID: {user3_id}")
    print(f"  Item 1 ID: {item1_id}")
    print(f"  Item 2 ID: {item2_id}")
    print(f"  Assignment 1 ID: {assignment1_id}")
    print(f"  Assignment 2 ID: {assignment2_id}")


if __name__ == "__main__":
    run_smoke_test()
