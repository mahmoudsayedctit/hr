import pytz
from datetime import datetime, date, timedelta, time
from dateutil.relativedelta import relativedelta
from odoo import models, fields, tools, api, exceptions, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.misc import format_date


class PolicyMixin(models.AbstractModel):
    _name = 'policy.mixin'

    def _get_float_from_time(self, time):
        str_time = datetime.strftime(time, "%H:%M")
        split_time = [int(n) for n in str_time.split(":")]
        float_time = split_time[0] + split_time[1] / 60.0
        return float_time

    @api.model
    def convert_date_to_my_tz(self, tz, date):
        new_date = pytz.utc.localize(date).astimezone(tz)
        final_date = datetime(day=new_date.day, year=new_date.year, month=new_date.month,
                              hour=new_date.hour, minute=new_date.minute, second=new_date.second)
        return final_date

    def _get_shift_intervals(self,emp, day):
        self.ensure_one()
        shifts = self.env['shift.working.time'].search([('employee_ids','in',emp.id),('month', '=', str(day.month))])
        if shifts:
            return shifts[0].shift_get_work_intervals(day)
        else:
            return [],0,0

    def _get_work_intervals(self, calendar, day_start, day_end, tz):
        self.ensure_one()
        return calendar.att_get_work_intervals(day_start, day_end, tz)

    def get_attendance_intervals(self, employee, day_start, day_end, tz):
        """

        :param employee:
        :param day_start:datetime the start of the day in datetime format
        :param day_end: datetime the end of the day in datetime format
        :return:
        """
        day_start_native = day_start.replace(tzinfo=tz).astimezone(
            pytz.utc).replace(tzinfo=None)
        day_end_native = day_end.replace(tzinfo=tz).astimezone(
            pytz.utc).replace(tzinfo=None)
        # day_start_native = self.convert_date_to_my_tz(employee_id=employee,date=day_start)
        # day_end_native = self.convert_date_to_my_tz(employee_id=employee,date=day_end)

        res = []
        attendances = self.env['hr.attendance'].sudo().search(
            [('employee_id', '=', employee.id),
             ('check_in', '>=', day_start_native),
             ('check_in', '<=', day_end_native)],
            order="check_in")
        for att in attendances:
            check_in = att.check_in
            check_out = att.check_out
            if not check_out:
                continue
            res.append((check_in, check_out))
        return res

    def _get_emp_leave_intervals(self, emp, start_datetime=None,
                                 end_datetime=None):
        leaves = []
        leave_obj = self.env['hr.leave']
        leave_ids = leave_obj.search([
            ('employee_id', '=', emp.id),
            ('state', '=', 'validate')])

        for leave in leave_ids:
            date_from = leave.date_from
            if end_datetime and date_from > end_datetime:
                continue
            date_to = leave.date_to
            if start_datetime and date_to < start_datetime:
                continue
            leaves.append((date_from, date_to,leave))
        return leaves

    def get_public_holiday(self, date, emp):
        public_holiday = []
        public_holidays = self.env['resource.calendar.leaves'].sudo().search(
            [('date_from', '<=', date), ('date_to', '>=', date)])
        for ph in public_holidays:
            emp_ids = self.env['hr.employee'].sudo().search(
                [('contract_id.resource_calendar_id', '=', ph.calendar_id.id)])
            if not emp_ids:
                return public_holidays
            if emp.id in emp_ids.ids:
                public_holiday.append(ph.id)
        return public_holiday

    def send_notification(self, recipient_group=None, recipient_users=None, subject='', body=''):
        self = self.sudo()
        # self.ensure_one()
        users = self.env['res.users']
        if recipient_group:
            if recipient_group.users.ids:
                users += recipient_group.users
        if recipient_users:
            if recipient_users.ids:
                users += recipient_users
        if users.ids:
            users_original_notify_type_dic = {user: user.notification_type for user in users}
            users.sudo().write({'notification_type': 'inbox'})
            recipient_partners = users.mapped('partner_id.id')
            # recipient_partners_names = users.mapped('partner_id.name')
            # print('recipient_partners_names',recipient_partners_names)

            post_vars = {'subject': _(subject),
                         'body': _(body),
                         'partner_ids': recipient_partners,
                         'message_type': "notification",
                         }
            print('post_vars', post_vars)
            [rec.message_post(**post_vars, ) for rec in self]
            for user in users:
                print('userrrr', user.name)
                user.notification_type = users_original_notify_type_dic[user]
                return True

    def _send_activity(self, recipient_group=None, recipient_users=None, message=''):
        self = self.sudo()
        # self.ensure_one()
        users = self.env['res.users']
        if recipient_group:
            if recipient_group.users.ids:
                users += recipient_group.users
        if recipient_users:
            if recipient_users.ids:
                users += recipient_users
        if users.ids:
            try:
                activity_type_id = self.env.ref("mail.mail_activity_data_todo").id
            except ValueError:
                activity_type_id = False
            for user in users:
                active_id = self.env["mail.activity"].sudo().create(
                    {
                        "activity_type_id": activity_type_id,
                        "note": _(message),
                        "user_id": user.id,
                        "res_id": self.id,
                        "res_name": self.display_name,
                        "res_model_id": self.env.ref("hr_attendance.model_hr_attendance").id,

                    }
                )
                print('active_id',active_id)
