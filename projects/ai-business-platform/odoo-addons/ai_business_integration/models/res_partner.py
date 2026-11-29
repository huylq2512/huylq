import re

from odoo import api, models


def normalize_vat(value):
    return re.sub(r'[^0-9A-Za-z]', '', value or '').upper()


class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.model
    def _ai_find_by_vat_or_name(self, vat=None, name=None):
        """Match an extracted vendor. Never creates anything.

        Order: VAT/tax code (normalised), then exact (case-insensitive) name.
        Returns ``(partner, how)`` with how in vat / name / ambiguous / none.
        ``partner`` is an empty recordset unless exactly one partner matches.
        Runs with the caller's rights.
        """
        vat_norm = normalize_vat(vat)
        if len(vat_norm) >= 4:
            candidates = self.search([('vat', '!=', False)]).filtered(
                lambda p: normalize_vat(p.vat) == vat_norm)
            candidates = candidates.commercial_partner_id
            if len(candidates) == 1:
                return candidates, 'vat'
            if len(candidates) > 1:
                return self.browse(), 'ambiguous'
        name = (name or '').strip()
        if name:
            candidates = self.search([('name', '=ilike', name.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_'))])
            candidates = candidates.commercial_partner_id
            if len(candidates) == 1:
                return candidates, 'name'
            if len(candidates) > 1:
                return self.browse(), 'ambiguous'
        return self.browse(), 'none'
