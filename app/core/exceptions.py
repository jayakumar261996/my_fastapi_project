from fastapi import HTTPException, status


class ResourceNotFoundException(HTTPException):
    """Resource not found"""

    def __init__(self, resource_name: str, resource_id=None):
        detail = f"{resource_name} not found"
        if resource_id:
            detail = f"{resource_name} with id {resource_id} not found"
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )


class PermissionDeniedException(HTTPException):
    """User does not have permission"""

    def __init__(self, detail: str = "You do not have permission to access this resource"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail
        )


class ConflictException(HTTPException):
    """Business rule violation or resource conflict"""

    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )


class ValidationException(HTTPException):
    """Validation error"""

    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )


class DuplicateResourceException(HTTPException):
    """Resource already exists"""

    def __init__(self, resource_name: str, field: str, value: str):
        detail = f"{resource_name} with {field} '{value}' already exists"
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail
        )


class UnauthorizedException(HTTPException):
    """Authentication failed"""

    def __init__(self, detail: str = "Could not validate credentials"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class InvalidRoleException(PermissionDeniedException):
    """User role does not meet requirements"""

    def __init__(self):
        super().__init__("Insufficient role privileges for this operation")


class UserInactiveException(HTTPException):
    """User account is inactive"""

    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )


class InvalidStateTransitionException(ConflictException):
    """Invalid state transition for resource"""

    def __init__(self, current_state: str, attempted_state: str):
        detail = f"Cannot transition from '{current_state}' to '{attempted_state}'"
        super().__init__(detail)


class ItemAlreadyAssignedException(ConflictException):
    """Item already has active assignment"""

    def __init__(self, item_id: int):
        detail = f"Item with id {item_id} is already assigned to a user"
        super().__init__(detail)


class CannotDeleteItemWithActiveAssignmentsException(ConflictException):
    """Cannot delete item with active assignments"""

    def __init__(self, item_id: int):
        detail = f"Cannot delete item {item_id} - it has active assignments"
        super().__init__(detail)


class SuperadminModificationException(PermissionDeniedException):
    """Superadmin cannot be modified by non-superadmin or themselves"""

    def __init__(self, detail: str = "Cannot modify superadmin profile"):
        super().__init__(detail)


class InvalidTargetUserException(PermissionDeniedException):
    """Cannot perform operation on target user"""

    def __init__(self, detail: str):
        super().__init__(detail)
