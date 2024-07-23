from odoo import fields, models, api


class HrApplicant(models.Model):
    _inherit = 'hr.applicant'
    
    basic_salary = fields.Float(string='Basic Salary',required=False)
    employee_gosi = fields.Boolean('Employee Gosi')
    gosi = fields.Float('Gosi', compute='_compute_applicant_gosi', store=True)
    saned = fields.Float('Saned', compute='_compute_applicant_gosi', store=True)
    employee_net_salary = fields.Float(string='Net Salary', required=False, compute='get_employee_net_salary')
    allowances_ids = fields.One2many(comodel_name="hr.applicant.allowance.line", inverse_name="applicant_id")
    employee_total_salary = fields.Float(string='Gross Salary', required=False, compute='get_employee_total_salary')
    allowances_amount = fields.Float(string='Allowances Amount', compute='_get_allowances_amount')
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id')


    @api.depends('basic_salary', 'allowances_amount')
    def get_employee_total_salary(self):
        for rec in self:
            rec.employee_total_salary = rec.allowances_amount + rec.basic_salary

    @api.depends('allowances_ids', 'employee_total_salary', 'allowances_ids.percent', )
    def _get_allowances_amount(self):
        for rec in self:
            rec.allowances_amount = rec.get_all_allowances()

    def get_all_allowances(self):
        return sum(self.allowances_ids.mapped('total'))

    def get_allowances_by_code(self, code=100):
        if code:
            allowances_ids = self.allowances_ids.filtered(lambda alw: alw.code == code)
            if allowances_ids:
                return sum(allowances_ids.mapped('total'))
            else:
                return 0.0
        else:
            return 0.0

    @api.depends('employee_total_salary', 'gosi', 'saned')
    def get_employee_net_salary(self):
        for rec in self:
            if rec.employee_gosi:
                rec.employee_net_salary = rec.employee_total_salary - rec.gosi - rec.saned
            else:
                rec.employee_net_salary = rec.employee_total_salary

    @api.depends('basic_salary', 'allowances_ids')
    def _compute_applicant_gosi(self):
        for rec in self:
            rec.gosi = 0.0
            rec.saned = 0.0
            housing_allowance = rec.allowances_ids.filtered(lambda l: l.allowance_id.type == 'housing')
            gosi_rate = housing_allowance.allowance_id.gosi_rate or 0.09
            saned_rate = housing_allowance.allowance_id.saned_rate or 0.0075
            if rec.basic_salary and housing_allowance.total and gosi_rate:
                rec.gosi = (rec.basic_salary + housing_allowance.total) * gosi_rate
            if rec.basic_salary and housing_allowance.total and saned_rate:
                rec.saned = (rec.basic_salary + housing_allowance.total) * saned_rate



