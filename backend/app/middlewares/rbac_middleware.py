from fastapi import Depends, HTTPException, status

from app.middlewares.auth_middleware import get_current_user
from app.models.user import User


def require_roles(*allowed_roles: str):
    """
    Dependency factory — NOT a dependency itself. Usage:

        @router.delete("/users/{id}")
        def delete_user(user: User = Depends(require_roles("admin"))):
            ...

    Returning a factory (rather than a single hardcoded dependency) lets each
    route declare exactly which roles it needs without writing a new
    dependency function per role combination — this is the pattern that
    scales as the RBAC matrix grows past 2-3 roles.
    """

    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role.name not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"This action requires one of the following roles: {', '.join(allowed_roles)}",
            )
        return current_user

    return dependency
