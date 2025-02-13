# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
import math
from datetime import datetime, time, timedelta,date

import pytz
from dateutil.relativedelta import relativedelta
from dateutil.rrule import rrule, DAILY, WEEKLY
from functools import partial
from itertools import chain
from pytz import timezone, utc

from odoo import api, fields, models, _
from odoo.addons.base.models.res_partner import _tz_get
from odoo.exceptions import ValidationError
from odoo.osv import expression
from odoo.tools.float_utils import float_round

from odoo.tools import date_utils, float_utils

MONTHS = [
    ('1', 'يناير'),
    ('2', 'فبراير'),
    ('3', 'مارس'),
    ('4', 'أبريل'),
    ('5', 'مايو'),
    ('6', 'يونيو'),
    ('7', 'يوليو'),
    ('8', 'أغسطس'),
    ('9', 'سبتمبر'),
    ('10', 'أكتوبر'),
    ('11', 'نوفمبر'),
    ('12', 'ديسمبر'),
]
def float_to_time(hours):
    """ Convert a number of hours into a time object. """
    if hours == 24.0:
        return time.max
    fractional, integral = math.modf(hours)
    return time(int(integral), int(float_round(60 * fractional, precision_digits=0)), 0)



class ShiftWorkingTime(models.Model):
    _name = 'shift.working.time'
    _description = "Shift Working Time"

    @api.model
    def default_get(self, fields):
        res = super(ShiftWorkingTime, self).default_get(fields)
        if not res.get('name') and res.get('company_id'):
            res['name'] = _('Working Hours of %s', self.env['res.company'].browse(res['company_id']).name)
        if 'full_time' in fields and not res.get('full_time'):
            company_id = res.get('company_id', self.env.company.id)
            company = self.env['res.company'].browse(company_id)
            res['full_time'] = company.resource_calendar_id.full_time_required_hours
        return res

    name = fields.Char(required=True)
    department_ids = fields.Many2many('hr.department')
    employee_ids = fields.Many2many('hr.employee')
    company_id = fields.Many2one('res.company', 'Company',default=lambda self: self.env.company)
    sequence = fields.Integer()
    limit_after = fields.Float(string='Limit/Hours After', required=True)
    limit_before = fields.Float(string='Limit/Hours Before ', required=True)
    average_hour = fields.Float(string='Average Hour Per Day', default=8)
    tz = fields.Selection(_tz_get, string='Timezone', required=True,
        default=lambda self: self._context.get('tz') or self.env.user.tz or self.env.ref('base.user_admin').tz or 'UTC',
        help="This field is used in order to define in which timezone the resources will work.")
    tz_offset = fields.Char(compute='_compute_tz_offset', string='Timezone offset', invisible=True)
    full_time = fields.Float(string='Full Time')
    work_time_rate = fields.Float(string='Work Time Rate')
    working_hours_ids = fields.One2many(comodel_name='working.hours', inverse_name='working_hour_id',
                                        string="Working Hours")

    @api.depends('tz')
    def _compute_tz_offset(self):
        for calendar in self:
            calendar.tz_offset = datetime.now(timezone(calendar.tz or 'GMT')).strftime('%z')

    @api.onchange('department_ids')
    def _onchange_department_ids(self):
        for rec in self:
            if rec.department_ids:
                employees = self.env['hr.employee'].search([('department_id','in',rec.department_ids.ids)])
                print('emploooooo', [employees.ids])
                if employees:
                    rec.employee_ids = employees.ids


class WorkingHours(models.Model):
    _name = 'working.hours'
    _inherit = "policy.mixin"
    _description = "Working Hours"

    working_hour_id = fields.Many2one('shift.working.time')
    day_of_week = fields.Selection([
        ('0', 'Monday'),
        ('1', 'Tuesday'),
        ('2', 'Wednesday'),
        ('3', 'Thursday'),
        ('4', 'Friday'),
        ('5', 'Saturday'),
        ('6', 'Sunday')
    ], 'Day of Week', compute='get_day_of_week')
    day_period = fields.Selection([
        ('morning', 'Morning'),
        ('evening', 'Evening')
    ], string="Day Period", default='morning')
    work_from = fields.Float(string='Work From', required=True)
    work_to = fields.Float(string='Work To', required=True)
    is_broken = fields.Boolean(string='Is Broken')
    work_entry_type_id = fields.Many2one('hr.work.entry.type', 'Work Entry Type',)
    day = fields.Date(string='Day', required=True)
    start_from = fields.Datetime(string='Start From', compute='get_start_end_date')
    end_to = fields.Datetime(string='End To', compute='get_start_end_date')

    @api.depends('day','work_from','work_to')
    def get_start_end_date(self):
        for rec in self:
            rec.start_from = rec.end_to = False
            combine = datetime.combine
            day = rec.day
            work_from = rec.work_from
            work_to = rec.work_to
            if day and work_from:
                dt0 = combine(day, float_to_time(work_from))
                rec.start_from = dt0
                print('dddddd',dt0)
            if day and work_to:
                if rec.is_broken:
                    new_day = day + timedelta(days=1)
                    dt1 = combine(new_day, float_to_time(work_to))
                    rec.end_to = dt1
                    print('dddddd1111',dt1)
                else:
                    dt1 = combine(day, float_to_time(work_to))
                    rec.end_to = dt1
                    print('dddddd1111',dt1)


    @api.depends('day')
    def get_day_of_week(self):
        for rec in self:
            rec.day_of_week = False
            if rec.day:
                rec.day_of_week = str(rec.day.weekday())
                print('dayyyyyyyy',rec.day.strftime("%A"))


class ShiftTimeWizard(models.TransientModel):
    _name = 'shift.time.wizard'
    _description = 'Shift Time Wizard'

    @api.model
    def default_get(self, fields):
        res = super(ShiftTimeWizard, self).default_get(fields)
        active_model = self._context.get('active_model')
        active_id = self._context.get('active_id')
        if active_model and active_id:
            active_obj = self.env[active_model]
            active_id_obj = active_obj.browse(active_id)
            res["month"] = active_id_obj.month
        return res

    month = fields.Selection(selection=MONTHS, string='Shift Of Month', required=True)
    work_from = fields.Float(string='Work From', required=True)
    work_to = fields.Float(string='Work To', required=True)

    def create_shift_lines(self):
        active_model = self._context.get('active_model')
        active_id = self._context.get('active_id')
        if active_model and active_id:
            active_obj = self.env[active_model]
            active_id_obj = active_obj.browse(active_id)

            start_date = date.today().replace(month=int(self.month), day=1)
            all_dates = [(start_date + timedelta(days=x)) for x in
                         range(((start_date + relativedelta(months=+1, day=1, days=-1)) - start_date).days + 1)]
            active_id_obj.working_hours_ids.unlink()
            for day in all_dates:
                print('day in line', day)
                vals = {
                    'day': day,
                    'work_from': self.work_from,
                    'work_to': self.work_to,
                    'working_hour_id': active_id,
                }
                active_id_obj.working_hours_ids.create(vals)
