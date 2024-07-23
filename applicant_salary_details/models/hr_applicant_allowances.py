from odoo import models, fields, api, exceptions
from odoo import tools, _
from odoo.exceptions import ValidationError


class Allowance(models.Model):
    _name = 'hr.applicant.allowance'
    _rec_name = 'name'
    _description = 'Allowance'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    _sql_constraints = [
        ('unique_code', 'UNIQUE(code)', _('Allowance Code must be unique!'))
    ]

    name = fields.Char(string="Allowance Name", required=True)
    ar_name = fields.Char(string="Arabic Name", required=True)
    active = fields.Boolean(string="Active", default=True)
    code = fields.Integer(string="Code", required=True)
    type = fields.Selection(
    string='Type',
    selection=[('housing', 'Housing'),
               ('mobile', 'Mobile'),
               ('transportation', 'Transportation'),
               ('other', 'Other'),
               ],
    required=False, )
    gosi_rate = fields.Float('Gosi Rate', default=0.09, digits=(12, 4))
    saned_rate = fields.Float('SANED Rate', default=0.0075, digits=(12, 4))


    def unlink(self):
        for record in self:
            applicant_lines = self.env['hr.applicant.allowance.line'].search_count([('applicant_id', '=', record.id)])
            if applicant_lines != 0:
                raise exceptions.ValidationError(
                    _('You can not delete that allowance is it used in employee contracts'))
        res = super(Allowance, self).unlink()
        return res


class ApplicantAllowanceLine(models.Model):
    _name = 'hr.applicant.allowance.line'
    _rec_name = 'allowance_id'
    _description = 'Applicant Allowance Line'

    allowance_id = fields.Many2one(comodel_name="hr.applicant.allowance", string="Allowance")
    code = fields.Integer(related="allowance_id.code", readonly=True)
    applicant_id = fields.Many2one(comodel_name="hr.applicant", string="Applicant")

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



    @api.depends('amount','percent','allowance_type','applicant_id.basic_salary')
    def _get_total(self):
        self = self.sudo()
        for rec in self:
            basic_salary = rec.applicant_id.basic_salary
            rec.total = rec.allowance_type == 'amount' and rec.amount or ((rec.percent / 100) * basic_salary)


