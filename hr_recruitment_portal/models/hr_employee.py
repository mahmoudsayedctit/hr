from odoo import fields, models, api


class HrEmployee(models.Model):
    _inherit = 'hr.employee'




    @api.model
    def create(self, values):
        # Add code here
        res = super(HrEmployee, self).create(values)
        if res.applicant_id.ids:
            for ap in res.applicant_id:
                ap.get_or_create_applicant_user_id()
                if ap.applicant_user_id:
                    res.user_id = ap.applicant_user_id.id
                ap.send_mails_after_create_employee()
        return res

