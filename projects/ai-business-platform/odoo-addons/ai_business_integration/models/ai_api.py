from odoo import api, fields, models, _
from odoo.exceptions import MissingError, UserError


class AiApi(models.AbstractModel):
    """Public, JSON-RPC friendly entry points for the AI service.

    Everything runs with the CALLER's rights (no sudo)."""
    _name = 'ai.api'
    _description = 'AI Public API'

    @api.model
    def get_product_price(self, product_id, partner_id=False, quantity=1.0, pricelist_id=False):
        """Unit price of a product from the native pricelist machinery.

        Pricelist choice: ``pricelist_id`` if given, else the partner's pricelist, else the
        first active pricelist of the company (none at all: the product list price). Computed for
        ``quantity`` and today's date.
        """
        try:
            quantity = float(quantity)
        except (TypeError, ValueError):
            raise UserError(_("The quantity must be a number.")) from None
        if quantity <= 0:
            raise UserError(_("The quantity must be positive."))

        product = self.env['product.product'].browse(int(product_id or 0)).exists()
        if not product:
            raise MissingError(_("Product %s does not exist.", product_id))
        product.check_access('read')

        partner = self.env['res.partner']
        if partner_id:
            partner = self.env['res.partner'].browse(int(partner_id)).exists()
            if not partner:
                raise MissingError(_("Partner %s does not exist.", partner_id))
            partner.check_access('read')

        Pricelist = self.env['product.pricelist']
        if pricelist_id:
            pricelist = Pricelist.browse(int(pricelist_id)).exists()
            if not pricelist:
                raise MissingError(_("Pricelist %s does not exist.", pricelist_id))
        else:
            pricelist = partner.property_product_pricelist if partner else Pricelist
            if not pricelist:
                pricelist = Pricelist.search(
                    [('active', '=', True), ('company_id', 'in', [self.env.company.id, False])], limit=1)
        if not pricelist:
            # Pricelists are an optional feature in Odoo 18: without any, the list price applies.
            return {
                'price': product.lst_price,
                'currency': self.env.company.currency_id.name,
                'pricelist_id': False,
                'pricelist_name': False,
                'product_id': product.id,
                'quantity': quantity,
            }
        pricelist.check_access('read')

        price = pricelist._get_product_price(product, quantity, date=fields.Date.context_today(self))
        currency = pricelist.currency_id
        return {
            'price': price,
            'currency': currency.name,
            'pricelist_id': pricelist.id,
            'pricelist_name': pricelist.name,
            'product_id': product.id,
            'quantity': quantity,
        }
