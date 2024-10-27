from odoo import fields, models, api


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    outgoing_num = fields.Char('Outgoing Serial No.',tracking=True,readonly=True)
    incoming_num = fields.Char('Incoming Serial No.',tracking=True,readonly=True)
    allowed_emp = fields.Selection(
        string='Allowed Employees',
        selection=[('all', 'All Employees'),
                   ('select', 'Selected Employees'),
                   ],default='all')
    employee_ids = fields.Many2many('hr.employee', string='Selected Employees',domain="[('department_id','=',id)]")
    incoming_ws_id = fields.Many2one('documents.folder', string='Incoming Workspace')
    outgoing_ws_id = fields.Many2one('documents.folder', string='Outgoing Workspace')
