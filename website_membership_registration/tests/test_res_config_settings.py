# Copyright 2026
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from unittest.mock import patch

from odoo.tests import TransactionCase, tagged

from ..controllers.main import sitemap_membership_registration


@tagged("post_install", "-at_install")
class TestMembershipRegistrationSettings(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.website = cls.env["website"].create(
            {
                "name": "Membership Registration Test Website",
                "domain": "https://membership-registration-test.example.com",
            }
        )

    def _create_settings(self, allow_registration):
        return self.env["res.config.settings"].create(
            {
                "website_id": self.website.id,
                "allow_membership_registration": allow_registration,
            }
        )

    def test_allow_membership_registration_setting_updates_website(self):
        self._create_settings(False).set_values()
        self.assertFalse(self.website.allow_membership_registration)

        self._create_settings(True).set_values()
        self.assertTrue(self.website.allow_membership_registration)

    def test_sitemap_includes_registration_when_enabled(self):
        self.website.allow_membership_registration = True
        with patch.object(
            type(self.env["website"]),
            "get_current_website",
            return_value=self.website,
        ):
            self.assertEqual(
                list(sitemap_membership_registration(self.env, None, None)),
                [{"loc": "/membership-registration"}],
            )
            self.assertEqual(
                list(sitemap_membership_registration(self.env, None, "/MEM")),
                [{"loc": "/membership-registration"}],
            )
            self.assertEqual(
                list(sitemap_membership_registration(self.env, None, "/contact")),
                [],
            )

    def test_sitemap_excludes_registration_when_disabled(self):
        self.website.allow_membership_registration = False
        with patch.object(
            type(self.env["website"]),
            "get_current_website",
            return_value=self.website,
        ):
            self.assertEqual(
                list(sitemap_membership_registration(self.env, None, None)),
                [],
            )

    def test_registration_link_is_present_in_settings_view(self):
        view = self.env.ref(
            "website_membership_registration.res_config_settings_view_form"
        )

        self.assertIn("/membership-registration", view.arch)
        self.assertIn("not allow_membership_registration", view.arch)
