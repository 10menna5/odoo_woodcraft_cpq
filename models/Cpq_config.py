from odoo import models,fields,api

class CpqConfig(models.Model):
    _name = "cpq.config"
    _description = "cpq materials"

    order_id = fields.Many2one('sale.order', string='Order')
    order_line_id = fields.Many2one('sale.order.line', string='Order Line', ondelete='cascade')
    line_type = fields.Selection([
        ('kitchen', 'Kitchen'),
        ('wardrobe', 'Wardrobe'),
    ], string='Type', required=True, default='kitchen')


    base_meters = fields.Float(string='Base Units (m)')
    wall_meters = fields.Float(string='Wall Units (m)')
    Material_id = fields.Many2one('materials')
    Finish_type = fields.Many2one('finish')
    Countertop_type = fields.Many2one('countertop')
    Countertop_lenght = fields.Float(default=1)
    Access_ids = fields.One2many('accessories.order', "config_id")


# //wardrobe
    Depth=fields.Float()
    Height=fields.Float()
    Width=fields.Float()
    Doors_counts=fields.Integer()
    Door_type=fields.Selection([    ('hinged', 'Hinged'),
    ('sliding', 'Sliding')])

    notes = fields.Text()

    def action_confirm_cpq(self):
        print("confirmmmmmmmmmmmmmmmmmmmmmmmmm.")