from odoo import fields, models, api, _
from dateutil.relativedelta import relativedelta
from datetime import datetime, date, timedelta, time
import pytz


class HrAttendance(models.Model):
    _name = 'hr.attendance'
    _inherit = ['hr.attendance', 'policy.mixin', 'mail.thread', 'mail.activity.mixin', ]

    day_type = fields.Char('Day Type', readonly=True)

    def _get_emp_leaves(self, emp):
        leaves = []
        leave_obj = self.env['hr.leave']
        leave_ids = leave_obj.search([
            ('employee_id', '=', emp.id),
            ('state', '=', 'validate')])

        for leave in leave_ids:
            date_from = leave.date_from
            date_to = leave.date_to
            leave_type = leave.holiday_status_id.name
            leaves.append((date_from, date_to, leave_type))
        return leaves

    def get_global_leaves(self, date):
        global_leaves = []
        leaves = self.env['resource.calendar.leaves'].sudo().search(
            [('date_from', '<=', date), ('date_to', '>=', date), ('resource_id', '=', False)])
        for leave in leaves:
            date_from = leave.date_from
            date_to = leave.date_to
            global_leaves.append((date_from, date_to))
        return global_leaves

    @api.model
    def create(self, vals):
        res = super(HrAttendance, self).create(vals)
        emp = 'employee_id' in vals and self.env['hr.employee'].browse(vals['employee_id'])
        recipient_group = self.env.ref('shift_policy_group_ctit.shift_group_hr')
        subject = "Notification about end of employee vacation"
        body = f"The vacation of ({emp.name}) has been ended and he/she back to work again"
        check_in_date = datetime.strptime(str(vals.get('check_in')), '%Y-%m-%d %H:%M:%S').date()
        leaves = res._get_emp_leaves(emp=emp)
        for leave in leaves:
            if check_in_date == leave[1].date() + relativedelta(days=1):
                res.send_notification(recipient_group=recipient_group, subject=subject, body=body)
                res._send_activity(message=body, recipient_group=recipient_group)
        work_days = emp.contract_id.resource_calendar_id.attendance_ids.mapped('dayofweek')
        day_str = str(check_in_date.weekday())
        global_leaves = res.get_global_leaves(date=check_in_date)
        if day_str in work_days:
            if global_leaves:
                for ph in global_leaves:
                    if ph[0].date() <= check_in_date <= ph[1].date():
                        res.update({'day_type': 'Global Leaves'})
            else:
                if leaves:
                    for leave in leaves:
                        if leave[0].date() <= check_in_date <= leave[1].date():
                            res.update({'day_type': 'Time Off Type:' + leave[2]})
                        else:
                            res.update({'day_type': 'Working Day'})
                else:
                    res.update({'day_type': 'Working Day'})
        else:
            res.update({'day_type': 'Weekend'})

        return res
