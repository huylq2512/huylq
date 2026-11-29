from datetime import timedelta

from odoo import Command, api, fields, models, _
from odoo.exceptions import UserError
from odoo.tools import float_compare

TOTAL_TOLERANCE = 0.01
STATUS_ORDER = {'extracted': 0, 'uncertain': 1, 'missing': 2}
CRITICAL_LINE_FIELDS = ('description', 'quantity', 'unit_price', 'line_total')
HEADER_LABELS = {
    'invoice_number': 'Invoice number', 'invoice_date': 'Invoice date', 'due_date': 'Due date',
    'currency': 'Currency', 'vendor_name': 'Vendor name', 'vendor_tax_code': 'Vendor tax code',
    'subtotal': 'Subtotal', 'tax_amount': 'Tax amount', 'total_amount': 'Total',
}


def _field(data, key):
    """Normalise one contract field {"value","status","confidence","note"}."""
    raw = data.get(key) if isinstance(data, dict) else None
    if not isinstance(raw, dict):
        return {'value': None, 'status': 'missing', 'confidence': None, 'note': None}
    status = raw.get('status') if raw.get('status') in STATUS_ORDER else 'uncertain'
    value = raw.get('value')
    if value is None or value == '':
        status, value = 'missing', None
    return {'value': value, 'status': status, 'confidence': raw.get('confidence'), 'note': raw.get('note')}


def _number(field):
    """Return (float or None, status). A non numeric value becomes None + uncertain."""
    value = field['value']
    if value is None:
        return None, field['status']
    try:
        return float(str(value).strip().replace(' ', '')) if isinstance(value, str) else float(value), field['status']
    except (TypeError, ValueError):
        return None, 'uncertain'


def _date(field):
    value = field['value']
    if value is None:
        return False, field['status']
    try:
        return fields.Date.to_date(str(value)[:10]) or False, field['status']
    except (TypeError, ValueError):
        return False, 'uncertain'


def _worst(*statuses):
    return max(statuses, key=lambda s: STATUS_ORDER.get(s, 1))


class AiExtractionWizard(models.TransientModel):
    _name = 'ai.extraction.wizard'
    _description = 'Review AI invoice extraction'

    move_id = fields.Many2one('account.move', required=True, readonly=True, ondelete='cascade')
    company_id = fields.Many2one(related='move_id.company_id')
    # header (editable)
    invoice_number = fields.Char()
    invoice_date = fields.Date()
    due_date = fields.Date()
    currency_code = fields.Char(string='Extracted currency', readonly=True)
    currency_id = fields.Many2one('res.currency')
    vendor_name = fields.Char()
    vendor_tax_code = fields.Char()
    partner_id = fields.Many2one('res.partner', string='Vendor', domain="[('is_company', '=', True)]")
    partner_match = fields.Char(readonly=True)
    create_partner = fields.Boolean(string='Create vendor if not found',
                                    help="Only when ticked is a new contact created, from the vendor name and tax code above.")
    customer_name = fields.Char(readonly=True)
    subtotal = fields.Float(digits=(16, 2))
    tax_amount = fields.Float(digits=(16, 2))
    total_amount = fields.Float(digits=(16, 2))
    line_ids = fields.One2many('ai.extraction.wizard.line', 'wizard_id', string='Lines')
    line_mode = fields.Selection([
        ('replace', 'Replace existing bill lines'), ('append', 'Add to existing bill lines'),
    ], default='replace', required=True)
    attention_text = fields.Text(string='Needs attention', readonly=True)
    issues_text = fields.Text(string='AI issues', readonly=True)
    # checks
    duplicate_move_ids = fields.Many2many('account.move', compute='_compute_checks', string='Possible duplicates')
    allow_duplicate = fields.Boolean(string='Create anyway (duplicate)')
    validation_errors = fields.Text(compute='_compute_checks')
    validation_warnings = fields.Text(compute='_compute_checks')
    confirmed = fields.Boolean(string='I have reviewed the data above')

    # ------------------------------------------------------------------
    # creation from the stored extraction
    # ------------------------------------------------------------------
    @api.model
    def _create_from_move(self, move):
        result = move.ai_extraction_result or {}
        flags = []

        def header(key):
            fld = _field(result, key)
            if fld['status'] != 'extracted':
                conf = '' if fld['confidence'] is None else ' (confidence %.0f%%)' % (float(fld['confidence']) * 100)
                flags.append('%s: %s%s%s' % (HEADER_LABELS.get(key, key), fld['status'], conf,
                                             ' - %s' % fld['note'] if fld['note'] else ''))
            return fld

        vals = {'move_id': move.id}
        for key in ('invoice_number', 'vendor_name', 'vendor_tax_code'):
            fld = header(key)
            vals[key] = str(fld['value']).strip() if fld['value'] is not None else False
        for key, target in (('invoice_date', 'invoice_date'), ('due_date', 'due_date')):
            vals[target], status = _date(header(key))
            if status == 'uncertain' and not any(f.startswith(HEADER_LABELS[key]) for f in flags):
                flags.append('%s: uncertain - unreadable date' % HEADER_LABELS[key])
        for key, target in (('subtotal', 'subtotal'), ('tax_amount', 'tax_amount'), ('total_amount', 'total_amount')):
            number, status = _number(header(key))
            vals[target] = number or 0.0
            if status == 'uncertain' and not any(f.startswith(HEADER_LABELS[key]) for f in flags):
                flags.append('%s: uncertain - not a number' % HEADER_LABELS[key])
        currency = header('currency')
        vals['currency_code'] = str(currency['value']).upper() if currency['value'] else False
        if vals['currency_code']:
            cur = self.env['res.currency'].search([('name', '=', vals['currency_code'])], limit=1)
            vals['currency_id'] = cur.id
            if not cur:
                flags.append('Currency %s is unknown or inactive in Odoo: the bill currency is not changed.' % vals['currency_code'])
        customer = _field(result, 'customer_name')
        vals['customer_name'] = customer['value'] or False

        partner, how = self.env['res.partner']._ai_find_by_vat_or_name(vals['vendor_tax_code'], vals['vendor_name'])
        vals['partner_id'] = partner.id
        vals['partner_match'] = {
            'vat': _("Matched by tax code"), 'name': _("Matched by exact name"),
            'ambiguous': _("Several contacts match: choose the vendor manually"),
            'none': _("No existing contact matches"),
        }[how]

        line_cmds = []
        lines = result.get('lines') if isinstance(result.get('lines'), list) else []
        for seq, raw in enumerate(lines, start=1):
            line_cmds.append(Command.create(self._prepare_line_vals(raw if isinstance(raw, dict) else {}, move, seq)))
        vals['line_ids'] = line_cmds
        vals['attention_text'] = '\n'.join(flags) or False
        issues = [i for i in (move.ai_extraction_issues or []) if isinstance(i, dict)]
        vals['issues_text'] = '\n'.join('[%s] %s: %s' % (i.get('severity', ''), i.get('code', ''), i.get('message', ''))
                                         for i in issues) or False
        return self.create(vals)

    @api.model
    def _prepare_line_vals(self, raw, move, sequence):
        parts = {k: _field(raw, k) for k in
                 ('description', 'product_code', 'quantity', 'unit_price', 'tax_rate', 'line_total')}
        qty, _s = _number(parts['quantity'])
        price, _s = _number(parts['unit_price'])
        rate, _s = _number(parts['tax_rate'])
        total, _s = _number(parts['line_total'])
        statuses = [parts[k]['status'] for k in CRITICAL_LINE_FIELDS]
        # missing product code / tax rate is normal, but uncertain values need attention
        statuses += ['uncertain' for k in ('product_code', 'tax_rate') if parts[k]['status'] == 'uncertain']
        for key, num in (('quantity', qty), ('unit_price', price), ('line_total', total)):
            if parts[key]['value'] is not None and num is None:
                statuses.append('uncertain')
        confidences = [float(p['confidence']) for p in parts.values() if p['confidence'] is not None]
        notes = [p['note'] for p in parts.values() if p['note']]
        product = self.env['product.product']
        code = str(parts['product_code']['value']).strip() if parts['product_code']['value'] is not None else ''
        if code:
            found = product.search([('default_code', '=', code)])
            if len(found) == 1:
                product = found
            else:
                notes.append(_("Product code '%s' does not match exactly one product.", code))
        tax = self.env['account.tax']
        if rate is not None:
            found = tax.search([
                ('type_tax_use', '=', 'purchase'), ('amount_type', '=', 'percent'),
                ('amount', '=', rate), ('company_id', '=', move.company_id.id)])
            if len(found) == 1:
                tax = found
            else:
                notes.append(_("No unique purchase tax of %s%%: Odoo default taxes apply.", rate))
        return {
            'sequence': sequence * 10,
            'description': parts['description']['value'] and str(parts['description']['value']) or False,
            'product_code': code or False,
            'product_id': product.id,
            'quantity': qty or 0.0,
            'unit_price': price or 0.0,
            'tax_rate': rate if rate is not None else 0.0,
            'tax_rate_given': rate is not None,
            'tax_id': tax.id,
            'line_total': total or 0.0,
            'status': _worst('extracted', *statuses),
            'confidence': min(confidences) if confidences else 0.0,
            'note': ' | '.join(notes) or False,
        }

    # ------------------------------------------------------------------
    # validation
    # ------------------------------------------------------------------
    def _find_duplicates(self):
        self.ensure_one()
        if not (self.partner_id and self.invoice_number):
            return self.env['account.move']
        candidates = self.env['account.move'].with_context(active_test=False).search([
            ('move_type', 'in', ('in_invoice', 'in_refund')),
            ('commercial_partner_id', '=', self.partner_id.commercial_partner_id.id),
            ('ref', '=', self.invoice_number.strip()),
            ('id', '!=', self.move_id.id),
        ])
        return candidates.filtered(lambda m: not float_compare(
            m.amount_total, self.total_amount, precision_rounding=m.currency_id.rounding or 0.01))

    def _validate(self):
        """Return (errors, warnings). Errors block the confirmation."""
        self.ensure_one()
        errors, warnings = [], []
        if not (self.invoice_number or '').strip():
            errors.append(_("Invoice number is required."))
        if not (self.partner_id or (self.create_partner and (self.vendor_name or '').strip())):
            errors.append(_("Vendor is required: choose an existing contact, or tick 'Create vendor if not found' with a vendor name."))
        if self.total_amount <= 0:
            errors.append(_("Total amount is required and must be positive."))
        if not self.line_ids:
            errors.append(_("The invoice has no lines."))
        today = fields.Date.context_today(self)
        if self.invoice_date:
            if self.invoice_date > today + timedelta(days=7):
                errors.append(_("The invoice date %s is in the future.", self.invoice_date))
            elif self.invoice_date < today - timedelta(days=3650):
                errors.append(_("The invoice date %s is more than 10 years ago.", self.invoice_date))
        if self.invoice_date and self.due_date and self.due_date < self.invoice_date:
            errors.append(_("The due date is before the invoice date."))
        lines_sum = 0.0
        for idx, line in enumerate(self.line_ids.sorted('sequence'), start=1):
            if not (line.description or line.product_id):
                errors.append(_("Line %s has no description and no product.", idx))
            if line.quantity <= 0:
                errors.append(_("Line %s: the quantity must be positive.", idx))
            lines_sum += line.quantity * line.unit_price
            if line.line_total and abs(line.quantity * line.unit_price - line.line_total) > TOTAL_TOLERANCE * max(1, line.quantity):
                warnings.append(_("Line %s: quantity x unit price differs from the extracted line total.", idx))
            if line.status != 'extracted':
                warnings.append(_("Line %s has %s values: please check it.", idx, line.status))
        if self.total_amount > 0 and self.line_ids:
            expected = lines_sum + self.tax_amount
            if abs(expected - self.total_amount) > TOTAL_TOLERANCE:
                errors.append(_(
                    "The total %(total).2f does not match lines %(lines).2f + tax %(tax).2f (= %(sum).2f). Correct the amounts.",
                    total=self.total_amount, lines=lines_sum, tax=self.tax_amount, sum=expected))
        if self.partner_id and not self.partner_id.commercial_partner_id.supplier_rank:
            warnings.append(_("The selected vendor has never been used as a supplier."))
        return errors, warnings

    @api.depends('invoice_number', 'partner_id', 'total_amount', 'tax_amount', 'invoice_date', 'due_date',
                 'create_partner', 'vendor_name', 'allow_duplicate', 'line_ids.quantity', 'line_ids.unit_price',
                 'line_ids.description', 'line_ids.product_id', 'line_ids.line_total', 'line_ids.status')
    def _compute_checks(self):
        for wiz in self:
            duplicates = wiz._find_duplicates() if wiz.move_id else self.env['account.move']
            errors, warnings = wiz._validate() if wiz.move_id else ([], [])
            if duplicates and not wiz.allow_duplicate:
                errors.append(_("Possible duplicate: %s already exist(s) for this vendor with the same invoice number and total. "
                                "Tick 'Create anyway' only if this is really a different bill.",
                                ', '.join(duplicates.mapped('display_name'))))
            wiz.duplicate_move_ids = duplicates
            wiz.validation_errors = '\n'.join(errors) or False
            wiz.validation_warnings = '\n'.join(warnings) or False

    # ------------------------------------------------------------------
    # confirm
    # ------------------------------------------------------------------
    def action_apply(self):
        self.ensure_one()
        move = self.move_id
        move._ai_check_user()
        move.check_access('write')
        if move.state != 'draft' or move.move_type != 'in_invoice':
            raise UserError(_("Only draft vendor bills can be updated by the AI extraction."))
        if move.ai_extraction_status != 'needs_review':
            raise UserError(_("This extraction was already applied or is no longer waiting for review."))
        if not self.confirmed:
            raise UserError(_("Tick 'I have reviewed the data above' to confirm."))
        errors, __ = self._validate()
        if not self.allow_duplicate and self._find_duplicates():
            errors.append(_("Possible duplicate bill found; tick 'Create anyway' to override."))
        if errors:
            raise UserError('\n'.join(errors))

        partner = self.partner_id
        if not partner:  # create_partner is guaranteed by _validate
            partner = self.env['res.partner'].create({
                'name': self.vendor_name.strip(), 'vat': self.vendor_tax_code or False, 'company_type': 'company',
            })
        vals = {'partner_id': partner.id, 'ref': self.invoice_number.strip()}
        if self.invoice_date:
            vals['invoice_date'] = self.invoice_date
        if self.due_date:
            vals['invoice_date_due'] = self.due_date
        if self.currency_id and self.currency_id != move.currency_id:
            vals['currency_id'] = self.currency_id.id
        commands = []
        if self.line_mode == 'replace':
            commands += [Command.delete(line.id) for line in move.invoice_line_ids]
        for line in self.line_ids.sorted('sequence'):
            line_vals = {
                'sequence': line.sequence,
                'name': line.description or line.product_id.display_name,
                'quantity': line.quantity,
                'price_unit': line.unit_price,
            }
            if line.product_id:
                line_vals['product_id'] = line.product_id.id
            if line.tax_id:  # otherwise Odoo's own defaults decide; nothing is invented
                line_vals['tax_ids'] = [Command.set(line.tax_id.ids)]
            commands.append(Command.create(line_vals))
        vals['invoice_line_ids'] = commands
        move.write(vals)  # draft only; action_post is never called
        move.write({'ai_extraction_status': 'applied'})
        body = _("AI extraction applied by %(user)s: %(count)s line(s) written to this DRAFT bill. "
                 "Review it and post it manually.", user=self.env.user.name, count=len(self.line_ids))
        if float_compare(move.amount_total, self.total_amount, precision_rounding=move.currency_id.rounding):
            body += ' ' + _("Warning: the Odoo total %(odoo).2f differs from the invoice total %(total).2f "
                            "(taxes are computed by Odoo).", odoo=move.amount_total, total=self.total_amount)
        move._ai_note(body)
        return {'type': 'ir.actions.act_window', 'res_model': 'account.move', 'res_id': move.id,
                'view_mode': 'form', 'target': 'main'}


class AiExtractionWizardLine(models.TransientModel):
    _name = 'ai.extraction.wizard.line'
    _description = 'Review AI invoice extraction line'
    _order = 'sequence, id'

    wizard_id = fields.Many2one('ai.extraction.wizard', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    description = fields.Char()
    product_code = fields.Char(readonly=True)
    product_id = fields.Many2one('product.product', string='Product')
    quantity = fields.Float(digits='Product Unit of Measure')
    unit_price = fields.Float(digits='Product Price')
    tax_rate = fields.Float(string='Extracted tax %', readonly=True)
    tax_rate_given = fields.Boolean(readonly=True)
    tax_id = fields.Many2one('account.tax', string='Tax', domain="[('type_tax_use', '=', 'purchase')]")
    line_total = fields.Float(string='Extracted line total', digits=(16, 2), readonly=True)
    status = fields.Selection([('extracted', 'Extracted'), ('uncertain', 'Uncertain'), ('missing', 'Missing')],
                              default='extracted', readonly=True)
    confidence = fields.Float(readonly=True, digits=(3, 2))
    note = fields.Char(readonly=True)
