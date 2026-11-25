from odoo import models,fields,api
from odoo.exceptions import ValidationError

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

    subtotal_price = fields.Float(
        string="Total Price",
        compute="_compute_subtotal_price",
        store=True
    )
    total_cost=fields.Float(
        compute="_compute_subtotal_price",
        store=True)

    @api.constrains('base_meters', 'wall_meters',"Height","Width")
    def _check_meters(self):
        for rec in self:
            if rec.line_type == 'kitchen' and rec.Countertop_lenght <= 0:
                raise ValidationError("Please enter valid countertop length for kitchens.")
            if rec.Height<= 0 and rec.line_type == 'wardrobe':
                raise ValidationError("Please enter valid Height meters (greater than 0).")
            if rec.Width <= 0 and rec.line_type == 'wardrobe':
                raise ValidationError("Please enter valid Width meters (greater than 0).")

    @api.depends(
        'line_type', 'base_meters', 'wall_meters',
        'Width', 'Height',
        'Material_id', 'Finish_type', 'Countertop_type',
        'Countertop_lenght',
        'Access_ids.quantity', 'Access_ids.type_id',
    )
    def _compute_subtotal_price(self):
        params = self.env['ir.config_parameter'].sudo()
        wall_factor = float(params.get_param('cpq.wall_factor', 0.7))
        waste = float(params.get_param('cpq.waste_percent', 0)) / 100
        margin = float(params.get_param('cpq.margin_percent', 0)) / 100

        for rec in self:
            mat = rec.Material_id.price
            fin = rec.Finish_type.price

            if rec.line_type == 'kitchen':
                # wall units are cheaper per meter than base units
                equivalent_m = rec.base_meters + rec.wall_meters * wall_factor
                material_cost = equivalent_m * (mat + fin)
                countertop_cost = rec.Countertop_type.price * rec.Countertop_lenght
            else:
                area = rec.Width * rec.Height
                material_cost = area * (mat + fin)
                countertop_cost = 0.0

            accessories_cost = sum(rec.Access_ids.mapped('subtotal_price'))

            cost = material_cost * (1 + waste) + countertop_cost + accessories_cost
            rec.total_cost=cost
            rec.subtotal_price = cost * (1 + margin)

    def action_confirm_cpq(self):
            order_id = self.env.context.get('default_order_id')

            if self.line_type == 'kitchen':
                product = self.env.ref('woodcraft_cpq.product_custom_kitchen')
            else:
                product = self.env.ref('woodcraft_cpq.product_custom_wardrobe')

            description = f"{product.name} - Material: {self.Material_id.name}, Finish: {self.Finish_type.name}"

            new_line = self.env['sale.order.line'].create({
                'order_id': order_id,
                'product_id': product.id,
                'name': description,
                'product_uom_qty': 1,
                'price_unit': self.subtotal_price,
                'purchase_price': self.total_cost,
            })
            self.order_line_id = new_line.id