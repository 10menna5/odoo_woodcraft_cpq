from odoo import models,fields,api

class model_sale_order(models.Model):
    _inherit = 'sale.order.line'

    def _open_cpq_wizard(self, line_type):
        order_id = self.env.context.get('order_id')

        action = self.env['ir.actions.actions']._for_xml_id('woodcraft_cpq.cpq_wizard')
        action['context'] = {
            'default_line_type': line_type,
            'default_order_id': order_id,
        }
        return action


    def action_add_kitchen(self):
        print("action_add_kitchen.............................>>")
        return self._open_cpq_wizard('kitchen')


    def action_add_wardrobe(self):
        print("action_add_wardrobe>>>>>>>>>>>>>>>>>>>>>")
        return self._open_cpq_wizard('wardrobe')
