from odoo import api, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    @api.model_create_multi
    def create(self, vals_list):
        users = super().create(vals_list)
        # Never write from /mail/data: that native messaging initialization route is read-only.
        # Existing users are provisioned by module data; new users get a private chat here.
        if self.env.registry.ready and self.env.ref('ai_business_integration.partner_odoo_ai', raise_if_not_found=False):
            for user in users.filtered(lambda u: u.active and not u.share):
                self.env['discuss.channel'].with_user(user)._ai_get_or_create_chat()
        return users
