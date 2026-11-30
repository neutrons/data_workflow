from django.contrib.auth.models import AnonymousUser
from django.template.loader import render_to_string
from django.test import RequestFactory, TestCase

from reporting.users.context_processors import site_notifications
from reporting.users.models import SiteNotification


class TestSiteNotifications(TestCase):
    def render_page(self, context=None):
        # base.html is what every page extends, and passing the request runs the context processors
        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        return render_to_string("base.html", context, request=request)

    def test_only_active_notifications(self):
        SiteNotification.objects.create(message="active", is_active=True)
        SiteNotification.objects.create(message="inactive", is_active=False)
        self.assertEqual(site_notifications(RequestFactory().get("/")), {"site_notifications": ["active"]})

    def test_shown_on_every_page(self):
        SiteNotification.objects.create(message="<b>Autoreduction is slow</b>", is_active=True)
        html = self.render_page()
        self.assertIn("<b>Autoreduction is slow</b>", html)  # admin-written HTML isn't escaped
        self.assertIn("$(document).ready(show_alert)", html)

    def test_shown_with_other_alerts(self):
        SiteNotification.objects.create(message="known issue", is_active=True)
        html = self.render_page({"user_alert": ["page error"]})
        self.assertIn("known issue", html)
        self.assertIn("page error", html)

    def test_no_alert_without_notifications(self):
        SiteNotification.objects.create(message="old issue", is_active=False)
        html = self.render_page()
        self.assertNotIn("old issue", html)
        self.assertNotIn("$(document).ready(show_alert)", html)
