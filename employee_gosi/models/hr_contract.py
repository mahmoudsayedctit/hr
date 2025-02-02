from odoo import fields, models, api


class Allowance(models.Model):
    _inherit = 'hr.allowance'

    type = fields.Selection(
    string='Type',
    selection=[('housing', 'Housing'),
               ('mobile', 'Mobile'),
               ('transportation', 'Transportation'),
               ('other', 'Other'),
               ],
    required=False, )
    gosi_rate = fields.Float('Gosi Rate',digits=(12, 4))
    saned_rate = fields.Float('SANED Rate',digits=(12, 4))


class HrContract(models.Model):
    _inherit = 'hr.contract'

    age = fields.Integer("Age", compute='compute_age',)
    employee_gosi = fields.Boolean('Employee Gosi')
    gosi = fields.Float('Gosi', compute='_compute_gosi',store=True)
    saned = fields.Float('Saned', compute='_compute_gosi',store=True)
    employee_net_salary = fields.Float(string='Net Salary', required=False,compute='get_employee_net_salary')

    # @api.depends('employee_total_salary','gosi','saned')
    @api.depends('gosi','saned')
    def get_employee_net_salary(self):
        for rec in self:
            if rec.employee_gosi:
                rec.employee_net_salary = rec.employee_total_salary - rec.gosi - rec.saned
            else:
                rec.employee_net_salary = rec.employee_total_salary



    @api.depends('employee_id.birthday')
    def compute_age(self):
        for r in self:
            if r.employee_id.birthday:
                r.age = fields.Date.today().year - r.employee_id.birthday.year
            else:
                r.age = 0

    @api.depends('wage','allowances_ids')
    def _compute_gosi(self):
        for rec in self:
            rec.gosi = 0.0
            rec.saned = 0.0
            housing_allowance = rec.allowances_ids.filtered(lambda l: l.allowance_id.type == 'housing')
            gosi_rate = housing_allowance.allowance_id.gosi_rate
            saned_rate = housing_allowance.allowance_id.saned_rate
            if rec.wage and housing_allowance.total and gosi_rate :
                rec.gosi = (rec.wage + housing_allowance.total) * gosi_rate
            if rec.wage and housing_allowance.total   and saned_rate:
                rec.saned = (rec.wage + housing_allowance.total) * saned_rate