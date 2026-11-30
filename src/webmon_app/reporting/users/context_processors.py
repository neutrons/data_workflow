from reporting.users.models import SiteNotification


def site_notifications(request):
    """Active site notifications, shown in the alert box on every page (see base.html)"""
    messages = SiteNotification.objects.filter(is_active=True).values_list("message", flat=True)
    return {"site_notifications": list(messages)}
