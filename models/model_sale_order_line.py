from odoo import models,fields,api

class model_sale_order(models.Model):
    _inherit = 'sale.order.line'

    cpq_config_ids = fields.One2many(
        'cpq.config', 'order_line_id', string='CPQ Details')

    def _open_cpq_wizard(self, line_type):
        order_id = self.env.context.get('order_id')

        action = self.env['ir.actions.actions']._for_xml_id('woodcraft_cpq.cpq_wizard')
        action['context'] = {
            'default_line_type': line_type,
            'default_order_id': order_id,
        }
        return action

    def action_add_kitchen(self):
        return self._open_cpq_wizard('kitchen')

    def action_add_wardrobe(self):
        return self._open_cpq_wizard('wardrobe')
