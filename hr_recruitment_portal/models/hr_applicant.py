from odoo import fields, models, api, _
from odoo import Command
from odoo.exceptions import ValidationError, UserError
from translate import Translator

affect_stage_fields = (
    'is_initail_qualify', 'is_first_interview', 'is_second_interview', 'is_accept_state',
    'is_reject_state', 'is_expire_state', 'is_invitation_state', 'is_job_offer_state',
)


class HrApplicantStage(models.Model):
    _inherit = 'hr.recruitment.stage'


    stage_type_help_selection = [(f,f.replace('is_','').replace('_',' ').upper()) for f in affect_stage_fields]

    state = fields.Selection(
        string='Portal State',
        selection=[('show_portal', 'Show Portal'), ('accepted', 'Accepted'), ('rejected', 'Rejected'), ],
        required=False, )
    available_in_portal = fields.Boolean(
        string='Available In Portal',
        default=True)
    is_initail_qualify = fields.Boolean(
        string='Is The Initial Qualification State',
        default=False)
    is_first_interview = fields.Boolean(
        string='Is The First Interview State',
        default=False)
    is_second_interview = fields.Boolean(
        string='Is The Second Interview State',
        default=False)
    is_accept_state = fields.Boolean(
        string='Is The Accept State',
        default=False)
    is_reject_state = fields.Boolean(
        string='Is The Reject State',
        default=False)
    is_expire_state = fields.Boolean(
        string='Is The Expire State',
        default=False)
    is_invitation_state = fields.Boolean(
        string='Is_invitation_state',
        required=False)
    is_job_offer_state = fields.Boolean(
        string='Is_job_offer_state',
        required=False)
    extra_mail_temps = fields.Many2many(
        comodel_name='mail.template',
        string='Extra Mail Templates', domain="[('model_id.model','=','hr.applicant')]")
    stage_type_help = fields.Selection(
        string='Stage Type',
        selection=stage_type_help_selection,
        default=False, )



class HrApplicant(models.Model):
    _name = 'hr.applicant'
    _inherit = ['portal.mixin', 'hr.applicant']


    signature = fields.Binary('Signature')
    signed_by = fields.Char('Signed By', )
    signed_on = fields.Datetime('Signed On')
    welcome_message = fields.Text('Invitation Message',
                                  help="This text is included in the email sent to new users of the portal.")

    applicant_user_id = fields.Many2one(
        comodel_name='res.users',
        string='Applicant User',
        copy=False)
    vals_test = fields.Text(
        string="Vals_test",
        required=False)
    reject_reason = fields.Text(
        string="Reject Reason",
        required=False, tracking=True)

    current_state_is = fields.Char(
        string='Cuurent_state_is',
        compute='get_current_state_is')
    it_department_email = fields.Char(string='It Department Email', compute='_get_it_department_email')
    cant_edit_again = fields.Boolean(
        string='Cant_edit_again',
        default=False, compute='get_cant_edit_again')
    ext = fields.Char('EXT')
    work_email = fields.Char('Work Email')
    stage_type_help = fields.Selection(
        string='Stage Type',
        related='stage_id.stage_type_help',store=True)
    country_id = fields.Many2one(comodel_name='res.country',  string='Nationality',   )
    employee_status= fields.Selection( string='Employment Status:',selection=[('employed', 'Employed'),     ('unemployed', 'Un-Employed'), ],  )
    age= fields.Integer(string='Age', )
    last_salary = fields.Float(string='Last salary',)
    marital_status = fields.Selection([ ('single', 'Single'),  ('married', 'Married')], string='Marital Status')
    gender = fields.Selection([ ('male', 'Male'),  ('female', 'Female')], string='Gender',  )
    approved_budget = fields.Selection([ ('yes', 'Yes'),  ('no', 'No')], string='Within Approved Budget',  )
    employee_category = fields.Selection([ ('direct_employee', 'Direct Employee'),('task_force', 'Task Force'),('trainee', 'Trainee')], string='Employee Category',  )
    recruit_justification = fields.Binary('Recruit Justification')
    current_employee = fields.Many2one('hr.employee', string='Current Employee')
    accommodation_allowance_percent = fields.Float(
        string='Accommodation Allowance Percent %',
        default=25)
    transportation_allowance_percent = fields.Float(
        string='Transportation Allowance Percent %',
        default=10)
    gausi_percent = fields.Float(
        string='Gausi Allowance Percent %',
        default=9.75)
    accommodation_allowance_amount = fields.Float(
        string='Accommodation Allowance Amount',
        compute='_get_salary')
    transportation_allowance_amount = fields.Float(
        string='Transportation Allowance Amount',
        compute='_get_salary')
    gausi_amount = fields.Float(
        string='Gosi Allowance Amount',
        compute='_get_salary')
    net_salary = fields.Float(
        string='Net Salary',
        compute='_get_salary')
    gross_salary = fields.Float(
        string='Gross Salary',
        compute='_get_salary')
    devision = fields.Char(
        string='Devision',
        required=False)
    work_location = fields.Many2one('res.partner',
        string='Work Location',
        required=False)
    work_hours = fields.Integer(
        string='Daily Working Hours',
        default=8,
        required=False,)
    work_days = fields.Integer(
        string='Weekly Working Days',
        default=6,
        required=False)
    weekend = fields.Integer(
        string='Rest Days Per Week',
        default=1,
        required=False)
    annual_leave = fields.Integer(
        string='Annual Leave (Days)',
        required=False)
    medical_services = fields.Text(
        string='Medical Services',
        required=False)
    air_tickets_policy = fields.Text(
        string="Air Tickets Policy",
        required=False)
    ticket_routes = fields.Text(
        string="Ticket Routes",
        required=False)
    probation_period = fields.Integer(
        string='Probation Period (days)',
        required=False)
    contract_period_year = fields.Integer(
        string="Contract Period (years)",
        required=False)
    contract_period_month = fields.Integer(
        string="Contract Period (Months)",
        required=False)
    job_offer_validity = fields.Integer(
        string="Job Offer Validity",
        required=False)
    disclaimer = fields.Text(
        string="Disclaimer",
        required=False)
    contract_type = fields.Selection(
        string='Contract Type',
        selection=[('limited', 'Limited'),
                   ('unlimited', 'Unlimited'), ],
        required=False, )
    join_date = fields.Date(
        string='Joining Date',
        required=False)
    offer_notes = fields.Text(
        string="Notes",
        required=False)


    def create_employee_from_applicant(self):
        action = super().create_employee_from_applicant()
        ctx = action['context']
        work_email = self.work_email
        ext = self.ext
        work_hours = self.work_hours
        work_days = self.work_days
        weekend = self.weekend
        if not work_email:
            raise ValidationError(_("You Must Fill The Work Email First"))
        if not ext:
            raise ValidationError(_("You Must Fill The EXT First"))
        if bool(ctx) and isinstance(ctx, dict):
            ctx.update({
                'default_work_email': work_email,
                'default_ext': ext,
                'default_user_id': self.applicant_user_id.id,
                'default_work_hours': work_hours,
                'default_work_days': work_days,
                'default_weekend': weekend,
            })
        action['context'] = ctx
        return action

    def get_created_or_set_partner(self):
        self = self.sudo()
        partner_id = self.partner_id
        if not partner_id:
            partner_id = self.env['res.partner'].search([('email', '=', self.email_from)], limit=1)
            if not partner_id.id:
                partner_id = self.env['res.partner'].create({
                    'is_company': False,
                    # 'type': 'private',
                    'email': self.email_from,
                    'phone': self.partner_phone,
                    'mobile': self.partner_mobile,
                    'name': self.partner_name,
                })
        if partner_id.id:
            partner_id.sudo().write({
                'email': self.email_from,
                'phone': self.partner_phone,
                'mobile': self.partner_mobile,
                'name': self.partner_name,
            })
        return partner_id

    @api.depends('emp_id', 'stage_id', 'stage_id.stage_type_help')
    def get_cant_edit_again(self):
        curr_usr = self.env.user
        can_edit_group_xml_id = 'hr_recruitment_portal.can_edit_application_after_create_employee'
        for rec in self:
            rec.cant_edit_again = False
            print('emp_id', rec.emp_id.name)
            if not curr_usr.has_group(can_edit_group_xml_id):
                if rec.emp_id.id and rec.stage_id.stage_type_help in ('is_reject_state','is_accept_state'):
                    rec.cant_edit_again = True

    def send_declare_stage_mail(self, values, stage_obj):
        # declare_partner_ids = self.env['res.partner']
        declare_mail_temp_xml_id = 'hr_recruitment_portal.declare_after_stage_template'
        declare_mail_temp = self.env.ref(declare_mail_temp_xml_id)
        main_temp_vals = {
            'body_html': declare_mail_temp.body_html,
            'email_to': declare_mail_temp.email_to,
        }
        declare_emp_ids = self.env['hr.employee']
        department_id = self.department_id
        department_id_val = values.get('department_id', False)
        if department_id_val:
            department_id = self.env['hr.department'].sudo().browse(department_id_val)
        dep_manager = department_id.manager_id
        if dep_manager.id:
            declare_emp_ids += dep_manager
        for emp in declare_emp_ids:
            email_to = emp.work_email or emp.address_home_id.email or emp.user_partner_id.email
            body_html = f'''
                            <div>
                                 Dear {emp.name},
                            </div
                            <div>
                                 This Email Is To Declare You That The Application '{self.name}' Is {stage_obj.name}
                            </div>
                        '''
            declare_mail_temp.sudo().write({
                'body_html': body_html,
                'email_to': email_to,
            })
            print(declare_mail_temp.body_html)
            print(declare_mail_temp.email_to)
            self.message_post_with_template(declare_mail_temp.id)
            declare_mail_temp.sudo().write(main_temp_vals)

    def write(self, values):
        # Add code here
        if self.cant_edit_again:
            can_edit_group_xml_id = 'hr_recruitment_portal.can_edit_application_after_create_employee'
            can_edit_group = self.env.ref(can_edit_group_xml_id)
            raise ValidationError(
                _(f"This Application Is In State {self.stage_id.name}, Only Users Has Group '{can_edit_group.name}' Can Edit"))
        if 'stage_id' in values:
            stage_id = values.get('stage_id', False)
            if stage_id:
                n_partner_id = self.get_created_or_set_partner()
                if n_partner_id.id:
                    print('n_partner_id', n_partner_id)
                    values.update({'partner_id': n_partner_id.id})
                    print('values', values)
                stage_obj = self.env['hr.recruitment.stage'].sudo().browse(stage_id)
                declare_stage_fields = ['is_accept_state', 'is_reject_state', 'is_expire_state']
                if stage_obj.stage_type_help == 'is_job_offer_state':
                    if 'basic_salary' in self:
                        if (not self.basic_salary or self.basic_salary == 0) and (
                                not values.get('basic_salary', False) or values.get('basic_salary') == 0):
                            raise ValidationError(_(f"Job Offer Can't Be Set With No Basic Salary"))
                if stage_obj.extra_mail_temps.ids:
                    for temp in stage_obj.extra_mail_temps:
                        print('temptemptemptemp', temp)
                        self.message_post_with_template(temp.id)
                # elif any(stage_obj[f] for f in declare_stage_fields):
                #     self.send_declare_stage_mail(values=values, stage_obj=stage_obj)
        return super(HrApplicant, self).write(values)

    # def _track_template(self, changes):
    #     res = super(HrApplicant, self)._track_template(changes)
    #     ctx = self._context
    #     applicant = self[0]
    #     if 'stage_id' in changes and applicant.stage_id.template_id:
    #         to_update_stage_key = ctx.get('to_update_stage_key', False)
    #         if to_update_stage_key:
    #             if to_update_stage_key in ['is_first_interview', 'is_second_interview']:

    def _get_it_department_email(self):
        for rec in self:
            rec.it_department_email = None
            email = self.env["ir.default"]._get('res.config.settings', 'it_department_email')
            if email:
                rec.it_department_email = email
                print('rec.it_department_email', rec.it_department_email)

    @api.depends('stage_id', *tuple(f"stage_id.{f}" for f in affect_stage_fields))
    def get_current_state_is(self):
        for rec in self:
            rec.current_state_is = False
            for f in affect_stage_fields:
                if rec.stage_id[f]:
                    rec.current_state_is = f

    def action_update_stage(self):
        self = self.sudo()
        ctx = self._context
        domain = ctx.get('other_dom',[])
        for rec in self:
            to_update_stage_key = ctx.get('to_update_stage_key', False)
            if to_update_stage_key:
                if to_update_stage_key in ['is_first_interview', 'is_second_interview']:
                    if not ctx.get('from_calendar_wizz', False):
                        calend_action = rec.action_makeMeeting()
                        if isinstance(calend_action, dict):
                            calend_action['view_mode'] = 'form'
                            return calend_action
                domain += [('stage_type_help', '=', to_update_stage_key)]
                # to_update_stage = self.env['hr.recruitment.stage'].search([(to_update_stage_key, '=', True)], limit=1)
                to_update_stage = self.env['hr.recruitment.stage'].search(domain, limit=1)
                if to_update_stage.id:
                    rec.write({'stage_id': to_update_stage.id})

    def translate_to_arabic(self,string):
        translator = Translator(to_lang='ar')
        try:
            translation = translator.translate(string)
        except Exception as e:
            translation = string
        return translation


    def _get_portal_return_action(self):
        """ Return the action used to display orders when returning from customer portal. """
        self.ensure_one()
        return self.env.ref('hr_recruitment.crm_case_categ0_act_job')

    def has_to_be_signed(self):
        finish_fields = ['is_accept_state', 'is_reject_state', 'is_expire_state']
        return self.stage_id.stage_type_help not in finish_fields
        # return not any(self.stage_id[f] for f in finish_fields)

    def _get_report_base_filename(self):
        self.ensure_one()
        return 'Job Offer-%s' % (self.name)

    def _compute_access_url(self):
        super(HrApplicant, self)._compute_access_url()
        for rec in self:
            rec.access_url = '/my/apps/%s' % (rec.id)
            print('777777777777', rec.access_url)

    def preview_application(self):
        # url = 'my/apps/{}'.format(self.id)
        url = self.get_portal_url()
        print('uuuuuuuuuuuu', url)
        return {
            'type': 'ir.actions.act_url',
            'target': 'self',
            'url': url,
        }

    def preview_employee(self):
        emp = self.emp_id
        print('emp name', emp.name)
        return {
            'name': _('Employees'),
            'view_mode': 'form',
            'res_model': 'hr.employee',
            'domain': [('id', '=', emp.id)],
            'res_id': emp.id,
            'type': 'ir.actions.act_window',
        }

    def partner_acces_grant(self, partner):
        partner = partner.sudo()
        ctx = {'active_model': 'res.partner', 'active_id': partner.id, 'active_ids': partner.ids, }
        grant_wizz = partner.env['portal.wizard'].with_context(ctx).create({})
        for u in grant_wizz.user_ids:
            print('uuuuuuuuuuuuuuuuuuu', u, u.email)
            if not u.is_portal:
                u.action_grant_access()
            else:
                u.action_invite_again()

    def send_user_invitation(self, user=False):
        if not user:
            user = self.applicant_user_id
        if user:
            template = False
            if user.state == 'new':
                template = self.env.ref('auth_signup.set_password_email', raise_if_not_found=False)
                user = user.with_context({'create_user': 1})
            elif user.state == 'active':
                template = self.env.ref('auth_signup.reset_password_email')
            if template:
                # main_mail_from = template.email_from
                # IrDefault = self.env['ir.default'].sudo()
                # new_mail_from = IrDefault.get('res.config.settings', 'hr_department_email')
                # if new_mail_from:
                user.action_reset_password()

    def send_mails_after_create_employee(self):
        self.send_user_invitation(user=self.applicant_user_id)
        hir_temp = self.env.ref('hr_recruitment_portal.mail_template_data_employee_hiring')
        it_temp = self.env.ref('hr_recruitment_portal.it_mail_template_data_employee_hiring')
        dep_manager_temp = self.env.ref('hr_recruitment_portal.department_manager_mail_employee_hiring')
        work_policy_temp = self.env.ref('hr_recruitment_portal.work_policy_nda_mail_template_data')
        self.message_post_with_template(hir_temp.id)
        self.message_post_with_template(it_temp.id)
        self.message_post_with_template(dep_manager_temp.id)
        self.message_post_with_template(work_policy_temp.id)

    def get_or_create_applicant_user_id(self):
        self = self.sudo()
        applicant_partner_id = self.partner_id
        applicant_user_id = self.applicant_user_id
        email_from = self.email_from
        if not applicant_user_id:
            if not applicant_partner_id:
                applicant_partner_id = self.get_created_or_set_partner()
                self.partner_id = applicant_partner_id.id
            rel_user_id = self.env['res.users'].search([('partner_id', '=', applicant_partner_id.id)], limit=1)
            if rel_user_id.id:
                applicant_user_id = rel_user_id
            else:
                if self.email_from:
                    new_user = self.env['res.users'].with_context(no_selfet_password=True).create({
                        'login': email_from,
                        'name': self.partner_name,
                        'partner_id': applicant_partner_id.id,
                        'groups_id': [
                            (6, 0,[self.env.ref('base.group_user').id,self.env.ref('hr.group_hr_user').id]),
                                      ],

                    })
                    applicant_user_id = new_user
            self.applicant_user_id = applicant_user_id.id
            # internal_group_xml_id = 'base.group_user'
            # portal_group_xml_id = 'base.group_portal'
            # if not applicant_user_id.has_group(internal_group_xml_id):
            #     internal_group = self.env.ref(internal_group_xml_id)
            #     internal_group.users = [(4, applicant_user_id.id)]
            # if applicant_user_id.has_group(portal_group_xml_id):
            #     portal_group = self.env.ref(portal_group_xml_id)
            #     portal_group.users = [(2, applicant_user_id.id)]

        return applicant_user_id

    # def set_applicant_user_id_and_partner(self):
    #     write_vals = self.get_applicant_user_id_and_partner_vals()
    #     if bool(write_vals) and isinstance(write_vals, dict):
    #         self.write(write_vals)

    @api.model
    def create(self, vals):
        res = super(HrApplicant, self).create(vals)
        if res.stage_id:
            part_id = res.get_created_or_set_partner()
            res.partner_id = part_id.id
        return res
