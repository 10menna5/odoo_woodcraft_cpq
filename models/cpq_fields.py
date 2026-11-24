from odoo import models,fields,api
from odoo.exceptions import ValidationError

class details(models.AbstractModel):
    _name='abstract.details'
    name=fields.Char(required=1)
    price=fields.Float()

    @api.constrains('price')
    def check_the_price(self):
        for rec in self:
            if rec.price<=0:
                raise ValidationError("enter the price")

class Material (models.Model):
    _name="materials"
    _inherit = ['abstract.details']
    _description = 'CPQ Material'

class Finish (models.Model):
    _name="finish"
    _description = 'CPQ Finish'
    _inherit=['abstract.details']

class Countertop (models.Model):
    _name="countertop"
    _description = 'CPQ Countertop'
    _inherit = ['abstract.details']


class Accessories(models.Model):
    _name = "accessories"
    _description = 'CPQ Accessory'
    _inherit = ['abstract.details']


class Accessories_order(models.Model):
    _name = "accessories.order"
    _description = 'CPQ Accessory Order Line'
    type_id=fields.Many2one('accessories',required=True)
    quantity=fields.Integer(default=1)
    config_id=fields.Many2one('cpq.config',required=True, ondelete='cascade')

    subtotal_price=fields.Float(compute='_compute_total_price' ,store=True)

    @api.depends('type_id','quantity')
    def _compute_total_price(self):
        for rec in self:
            rec.subtotal_price=rec.quantity*(rec.type_id.price)
            #








