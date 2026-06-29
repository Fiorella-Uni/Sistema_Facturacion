from datetime import datetime
from functools import wraps

from django.core.exceptions import PermissionDenied


def staff_required(view_func):
    """Decorador: levanta 403 si el usuario no es staff (autenticado o no)."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def audit_action(action_name):
    """Imprime auditoria basica en consola."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = request.user if request.user.is_authenticated else 'Anonymous'
            ip = request.META.get('REMOTE_ADDR', 'unknown')

            print(
                f'[AUDIT] {datetime.now()} | '
                f'User: {user} | '
                f'Action: {action_name} | '
                f'Method: {request.method} | '
                f'Path: {request.path} | '
                f'IP: {ip}'
            )

            response = view_func(request, *args, **kwargs)

            print(f'[AUDIT] COMPLETED: {action_name} by {user}')

            return response

        return wrapper

    return decorator