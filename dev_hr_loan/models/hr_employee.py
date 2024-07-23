# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015 DevIntelle Consulting Service Pvt.Ltd (<http://www.devintellecs.com>).
#
#    For Module Support : devintelle@gmail.com  or Skype : devintelle 
#
##############################################################################

from odoo import models, fields, api, _


class hr_employee(models.Model):
    _inherit = 'hr.employee'

    loan_request = fields.Integer('Loan Request Per Year', default=1, required=True)
    address_home_id = fields.Many2one('res.partner', groups="base.group_user")
    ar_name = fields.Char('Arabic Name')
    signature = fields.Html('Signature')
    zknumber = fields.Char("Number zk")
    personal_mobile = fields.Char(
        string='Mobile',
        related='address_home_id.mobile', store=True,
        help="Personal mobile number of the employee")
    joining_date = fields.Date(string='Joining Date')
    id_expiry_date = fields.Date(
        string='Expiry Date',
        help='Expiry date of Identification ID')
    passport_expiry_date = fields.Date(
        string='Expiry Date',
        help='Expiry date of Passport ID')
    id_attachment_id = fields.Many2many(
        'ir.attachment', 'id_attachment_rel',
        'id_ref', 'attach_ref',
        string="Attachment",
        help='You can attach the copy of your Id')
    passport_attachment_id = fields.Many2many(
        'ir.attachment',
        'passport_attachment_rel',
        'passport_ref', 'attach_ref1',
        string="Attachment",
        help='You can attach the copy of Passport')
    fam_ids = fields.One2many(
        'hr.employee.family', 'employee_id',
        string='Family', help='Family Information')
    is_design_manager = fields.Boolean(string='Is Design Manager')
    hiring_date = fields.Date(string="Hiring Date")
    doj = fields.Date(string="D.O.J.")
    last_working_date = fields.Date(string='Last working Day  ', required=False)
    resignation_date = fields.Date(string='Employee Resignation Date')
    fax = fields.Char(string='Fax', required=False)
    reason_of_resignation = fields.Text(string='Employee Reason of Resignation')
    work_obstacles = fields.Text(string='Employee work obstacles')
    gained_experiences_skills = fields.Text(string='Gained Experiences And Skills')
    opinions_reduce_resignations = fields.Text(string='Opinions Reduce Resignations')
    others = fields.Text(string='Others')
    labor_law_article = fields.Char(string='Labor Law Article')
    family_count = fields.Integer(string='Family Count')
    remaining_notice_period = fields.Integer(string='Remaining Notice Period (days)')
    ramp_pass = fields.Selection(string='Ramp Pass', selection=[('received', 'RECEIVED'), ('na', 'N/A'),
                                                                ('experience_letter', 'EXPERIENCE LETTER'),])




class hr_employee_public(models.Model):
    _inherit = 'hr.employee.public'

    loan_request = fields.Integer('Loan Request Per Year', default=1, required=True)

    address_home_id = fields.Many2one('res.partner', groups="base.group_user")
    ar_name = fields.Char('Arabic Name')
    signature = fields.Html('Signature')
    zknumber = fields.Char("Number zk")
    personal_mobile = fields.Char(
        string='Mobile',
        related='address_home_id.mobile', store=True,
        help="Personal mobile number of the employee")
    joining_date = fields.Date(string='Joining Date')
    id_expiry_date = fields.Date(
        string='Expiry Date',
        help='Expiry date of Identification ID')
    passport_expiry_date = fields.Date(
        string='Expiry Date',
        help='Expiry date of Passport ID')
    id_attachment_id = fields.Many2many(
        'ir.attachment', 'id_attachment_rel',
        'id_ref', 'attach_ref',
        string="Attachment",
        help='You can attach the copy of your Id')
    passport_attachment_id = fields.Many2many(
        'ir.attachment',
        'passport_attachment_rel',
        'passport_ref', 'attach_ref1',
        string="Attachment",
        help='You can attach the copy of Passport')
    fam_ids = fields.One2many(
        'hr.employee.family', 'employee_id',
        string='Family', help='Family Information')
    is_design_manager = fields.Boolean(string='Is Design Manager')
    # has_special_max_flight_hours_month = fields.Boolean(
    #     string='Has Special Maximum Flight Hours',
    #     default=False)
    # special_max_flight_hours_month = fields.Float(
    #     string='Special Maximum Flight Hours', )
    # total_flight_hours = fields.Float(
    #     string='Total Flight Hours',)
    # total_flight_hours_this_month = fields.Float(
    #     string='Total Flight Hours / This Month',)
    # total_flight_count = fields.Integer(
    #     string='All Flights',
    #     required=False)
    # total_arrival_hours = fields.Float(
    #     string='Total arrival Hours',)
    # total_arrival_hours_this_month = fields.Float(
    #     string='Total arrival Hours / This Month',)
    # total_arrival_count = fields.Integer(
    #     string='All arrivals',)
    # total_departure_hours = fields.Float(
    #     string='Total departure Hours',)
    # total_departure_hours_this_month = fields.Float(
    #     string='Total departure Hours / This Month',)
    # total_departure_count = fields.Integer(
    #     string='All departures',)
    hiring_date = fields.Date(string="Hiring Date")
    doj = fields.Date(string="D.O.J.")
    last_working_date = fields.Date(string='Last working Day  ', required=False)
    resignation_date = fields.Date(string='Employee Resignation Date')
    fax = fields.Char(string='Fax', required=False)
    reason_of_resignation = fields.Text(string='Employee Reason of Resignation')
    work_obstacles = fields.Text(string='Employee work obstacles')
    gained_experiences_skills = fields.Text(string='Gained Experiences And Skills')
    opinions_reduce_resignations = fields.Text(string='Opinions Reduce Resignations')
    others = fields.Text(string='Others')
    labor_law_article = fields.Char(string='Labor Law Article')
    family_count = fields.Integer(string='Family Count')
    remaining_notice_period = fields.Integer(string='Remaining Notice Period (days)')
    ramp_pass = fields.Selection(string='Ramp Pass', selection=[('received', 'RECEIVED'), ('na', 'N/A'),
                                                                ('experience_letter', 'EXPERIENCE LETTER'),])







# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
