from odoo import fields, models, api
from datetime import datetime, date, timedelta, time


class HrLeave(models.Model):
    _inherit = 'hr.leave'

    include_weekend = fields.Boolean('Include Weekend')
    show_include_weekend = fields.Boolean('Show Include Weekend', compute='_get_show_include_weekend')
    weekend_count = fields.Integer('Weekend Count', compute='_get_show_include_weekend')

    @api.depends('request_date_from','request_date_to')
    def _get_show_include_weekend(self):
        for rec in self:
            rec.show_include_weekend = False
            rec.weekend_count = 0
            resource_calendar_id = rec.employee_id.resource_calendar_id or self.env.company.resource_calendar_id
            attendance_ids = resource_calendar_id.attendance_ids
            dayofweek = attendance_ids.mapped('dayofweek')
            print('dayofweek',dayofweek)
            if rec.request_date_from and rec.request_date_to:
                all_dates = [(rec.request_date_from + timedelta(days=x)) for x in
                             range((rec.request_date_to - rec.request_date_from).days + 1)]
                for day in all_dates:
                    if str(day.weekday()) not in dayofweek:
                        rec.show_include_weekend = True
                        rec.weekend_count += 1
                        print('day',day,':',str(day.weekday()))
                print('rec.show_include_weekend',rec.show_include_weekend)
                print('weekend_count',rec.weekend_count)

    @api.onchange('include_weekend')
    def _onchange_include_weekend(self):
        for rec in self:
            if rec.include_weekend:
                if rec.weekend_count > 0:
                    rec.number_of_days += rec.weekend_count
            else:
                rec._compute_number_of_days()

