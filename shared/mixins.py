from django.contrib.auth.mixins import UserPassesTestMixin


class StaffRequiredMixin(UserPassesTestMixin):
    """Permite acceso solo a usuarios staff."""

    def test_func(self):
        return self.request.user.is_staff