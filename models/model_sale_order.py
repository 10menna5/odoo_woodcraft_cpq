from odoo import models, fields, api
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    cpq_approval_state = fields.Selection([
        ('none', 'No Approval Needed'),
        ('waiting', 'Waiting Manager Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], string='CPQ Approval Status', default='none',
        copy=False, tracking=True)

    cpq_needs_approval = fields.Boolean(
        compute='_compute_cpq_needs_approval', store=True)

    cpq_total_cost = fields.Float(
        string="CPQ Cost", compute='_compute_cpq_margin', store=True,
        groups="woodcraft_cpq.group_cpq_manager")
    cpq_margin_percent = fields.Float(
        string="CPQ Margin (%)", compute='_compute_cpq_margin', store=True,
        group_operator='avg', groups="woodcraft_cpq.group_cpq_manager")

    cpq_confirmed_count = fields.Integer(
        string="Confirmed Orders",
        compute='_compute_cpq_confirmed_count',
        store=True,
        groups="woodcraft_cpq.group_cpq_manager"
    )
    cpq_quotation_count = fields.Integer(
        string="Total Quotations",
        default=1,
        groups="woodcraft_cpq.group_cpq_manager"
    )
    @api.depends('state')
    def _compute_cpq_confirmed_count(self):
        for order in self:
            order.cpq_confirmed_count = 1 if order.state in ('sale', 'done') else 0
    @api.depends('order_line.purchase_price',
                 'order_line.product_uom_qty', 'amount_untaxed')
    def _compute_cpq_margin(self):
        for order in self:
            order.cpq_total_cost = sum(
                l.purchase_price * l.product_uom_qty for l in order.order_line)
            order.cpq_margin_percent = order._get_order_margin_percent() or 0.0

    @api.depends('order_line.purchase_price',
                 'order_line.product_uom_qty',
                 'amount_untaxed')
    def _compute_cpq_needs_approval(self):
        min_margin = self._get_min_margin_percent()
        for order in self:
            margin = order._get_order_margin_percent()
            needs = margin is not None and margin < min_margin
            order.cpq_needs_approval = needs
            if (not needs
                    and order.state in ('draft', 'sent')
                    and order.cpq_approval_state != 'none'):
                order.cpq_approval_state = 'none'

    def _get_order_margin_percent(self):
        self.ensure_one()
        cost = sum(l.purchase_price * l.product_uom_qty
                   for l in self.order_line)
        if cost <= 0:
            return None
        return (self.amount_untaxed - cost) / cost * 100

    def _get_min_margin_percent(self):
        params = self.env['ir.config_parameter'].sudo()
        return float(params.get_param('cpq.min_margin_percent', 10))

    def _needs_approval(self):
        self.ensure_one()
        margin = self._get_order_margin_percent()
        return margin is not None and margin < self._get_min_margin_percent()

    def _check_cpq_manager(self):
        if not self.env.user.has_group('woodcraft_cpq.group_cpq_manager'):
            raise UserError("Only a manager can do this.")

    def action_confirm(self):
        for order in self:
            if order.cpq_approval_state != 'approved' and order._needs_approval():
                if order.cpq_approval_state == 'rejected':
                    raise UserError(
                        "This quotation was rejected. Revise the pricing first.")
                raise UserError(
                    "Margin is below the minimum. "
                    "Click 'Request Approval' before confirming.")
        return super().action_confirm()

    def action_cpq_request_approval(self):
        for order in self:
            margin = order._get_order_margin_percent()
            if not order._needs_approval():
                raise UserError("Margin is fine, no approval needed.")
            order.cpq_approval_state = 'waiting'
            order.message_post(
                body=f"Margin ({margin:.1f}%) is below the minimum "
                     f"({order._get_min_margin_percent():.1f}%). "
                     "Waiting for manager approval.")

    def action_cpq_approve(self):
        self._check_cpq_manager()
        for order in self:
            order.cpq_approval_state = 'approved'
            engineer = order.user_id or order.create_uid
            order.message_post(
                body=f"<b>Approved</b> by {self.env.user.name}. "
                     "You can now confirm the order.",
                partner_ids=[engineer.partner_id.id],
                message_type='comment',
                subtype_xmlid='mail.mt_comment')

    def action_cpq_reject(self):
        self._check_cpq_manager()
        for order in self:
            order.cpq_approval_state = 'rejected'
            engineer = order.user_id or order.create_uid
            order.message_post(
                body=f"<b>Rejected</b> by {self.env.user.name}. "
                     "Please revise the pricing.",
                partner_ids=[engineer.partner_id.id],
                message_type='comment',
                subtype_xmlid='mail.mt_comment')