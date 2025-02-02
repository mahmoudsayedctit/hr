# -*- coding: utf-8 -*-

from odoo import models, fields, api, exceptions
from odoo import tools, _
from odoo.exceptions import ValidationError


class Allowance(models.Model):
    _name = 'hr.allowance'
    _rec_name = 'name'
    _description = 'Allowance'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    _sql_constraints = [
        ('unique_code', 'UNIQUE(code)', _('Allowance Code must be unique!'))
    ]

    name = fields.Char(string="Allowance Name", required=True)
    active = fields.Boolean(string="Active", default=True)
    code = fields.Integer(string="Code", required=True)

    def unlink(self):
        for record in self:
            contract_lines = self.env['hr.contract.allowance.line'].search_count([('contract_id', '=', record.id)])
            if contract_lines != 0:
                raise exceptions.ValidationError(
                    _('You can not delete that allowance is it used in employee contracts'))
        res = super(Allowance, self).unlink()
        return res


class ContractAllowanceLine(models.Model):
    _name = 'hr.contract.allowance.line'
    _rec_name = 'allowance_id'
    _description = 'Contract Allowance Line'

    allowance_id = fields.Many2one(comodel_name="hr.allowance", string="Allowance")
    code = fields.Integer(related="allowance_id.code", readonly=True)
    contract_id = fields.Many2one(comodel_name="hr.contract", string="Contract")

    allowance_type = fields.Selection(
        string='Allowance Type',
        selection=[('percent', 'Percentage'),
                   ('amount', 'Amount'), ],
        required=True, )
    percent = fields.Float(
        string='Percentage',
        default=0)
    amount = fields.Float(string="Amount")
    total = fields.Float(
        string='Total',
        compute='_get_total')



    @api.depends('amount','percent','allowance_type','contract_id.wage')
    def _get_total(self):
        self = self.sudo()
        for rec in self:
            wage = rec.contract_id.wage
            rec.total = rec.allowance_type == 'amount' and rec.amount or ((rec.percent / 100) * wage)








class Contract(models.Model):
    # _name = "hr.contract"
    _inherit = 'hr.contract'

    @api.constrains('state')
    def _check_state(self):
        for record in self:
            if record.state == 'open':
                contract_ids = self.env['hr.contract'].search(
                    [('employee_id', '=', record.employee_id.id), ('state', '=', 'open')])
                if len(contract_ids) > 1:
                    raise exceptions.ValidationError(_('Employee Must Have Only One Running Contract'))

    allowances_ids = fields.One2many(comodel_name="hr.contract.allowance.line", inverse_name="contract_id")
    employee_total_salary = fields.Float(string='Gross Salary', required=False,compute='get_employee_total_salary')
    allowances_amount = fields.Float( string='Allowances Amount',compute='_get_allowances_amount')
    structure_id= fields.Many2one(
        comodel_name='hr.payroll.structure',
        string='Salary Structure',domain="[('type_id', '=?', structure_type_id)]",
        required=True)




    @api.depends('wage','allowances_amount')
    def get_employee_total_salary(self):
        for rec in self:
            rec.employee_total_salary = rec.allowances_amount + rec.wage



    # @api.onchange('employee_total_salary','allowances_amount','allowances_ids')
    # def update_net_salary(self):
    #     if self.allowances_amount>self.employee_total_salary:
    #         raise ValidationError(_('Error! Employee Salary Must > His Allowances.'))
    #     self.wage=self.employee_total_salary-self.allowances_amount



    
    @api.depends('allowances_ids',  'employee_total_salary' , 'allowances_ids.percent',  )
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
        
        
        
