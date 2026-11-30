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
            rec.total_cost = cost
            rec.subtotal_price = cost * (1 + margin)

    @api.constrains('line_type', 'base_meters', 'wall_meters',
                    'Countertop_type', 'Countertop_lenght', 'Width', 'Height')
    def _check_meters(self):
        for rec in self:
            if rec.line_type == 'kitchen':
                if rec.base_meters <= 0 and rec.wall_meters <= 0:
                    raise ValidationError("Enter the base or wall units length.")
                if rec.Countertop_type and rec.Countertop_lenght <= 0:
                    raise ValidationError("Enter a valid countertop length.")
            elif rec.Width <= 0 or rec.Height <= 0:
                raise ValidationError("Width and height must be greater than 0.")

    def action_confirm_cpq(self):
        self.ensure_one()
        order = self.order_id or self.env['sale.order'].browse(
            self.env.context.get('default_order_id'))
        if not order:
            raise ValidationError("Open this form from a quotation.")
        if not (self.Material_id and self.Finish_type):
            raise ValidationError("Please select a material and a finish.")

        product = self.env.ref(
            'woodcraft_cpq.product_custom_kitchen' if self.line_type == 'kitchen'
            else 'woodcraft_cpq.product_custom_wardrobe')

        if self.line_type == 'kitchen':
            size = f"Base {self.base_meters:g} m, Wall {self.wall_meters:g} m"
        else:
            size = f"{self.Width:g} x {self.Height:g} x {self.Depth:g} m"
        name = (f"{product.name} - {self.Material_id.name} / "
                f"{self.Finish_type.name}, {size}")

        vals = {
            'name': name,
            'price_unit': self.subtotal_price,
            'purchase_price': self.total_cost,
        }
        if self.order_line_id:
            self.order_line_id.write(vals)  # update, don't duplicate
        else:
            self.order_line_id = self.env['sale.order.line'].create({
                **vals,
                'order_id': order.id,
                'product_id': product.id,
                'product_uom_qty': 1,
            })
        self.order_id = order
        return {'type': 'ir.actions.act_window_close'}