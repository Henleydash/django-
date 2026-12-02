from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Réserve une vue aux administrateurs du restaurant."""

    def test_func(self):
        return self.request.user.is_restaurant_admin
