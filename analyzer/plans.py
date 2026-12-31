"""Plan limits. To upgrade a user, add them to a group named "pro" in /admin/."""
from django.utils import timezone

from .models import Usage

FREE_MONTHLY_LIMIT = 5


def is_pro(user):
    return user.groups.filter(name="pro").exists()


def remaining(user):
    """Analyses left this month, or None for unlimited."""
    if is_pro(user):
        return None
    start = timezone.localtime().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    used = Usage.objects.filter(user=user, created_at__gte=start).count()
    return max(FREE_MONTHLY_LIMIT - used, 0)
