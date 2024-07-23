from odoo import fields, models, api,_
from lxml import etree
import json



class HrApplicant(models.Model):
    _inherit = 'hr.applicant'

    lang_level_selection = [('low', 'Low'),('medium', 'Medium'),('high', 'High')]




    en_level = fields.Selection(
        string='English Level',
        selection=lang_level_selection,
        required=False, )
    ar_level = fields.Selection(
        string='Arabic Level',
        selection=lang_level_selection,
        required=False, )
    experience_years_no = fields.Integer(
        string='Number Of Years Of Experience',
        required=False)
    birthdate = fields.Date(
        string='Birth Date',
        required=False)

    en_first_name = fields.Char('En First Name')
    en_sec_name = fields.Char('En Second Name')
    en_last_name = fields.Char('En Last Name')
    ar_name = fields.Char('Arabic Name')


    @api.onchange('en_first_name','en_sec_name','en_last_name')
    def get_employee_name(self):

        for partner_name in self:
            if self.en_first_name:
                fname = self.en_first_name
            else:
                fname = ''
            if self.en_sec_name:
                mname = self.en_sec_name
            else:
                mname = ''
            if self.en_last_name:
                lname = self.en_last_name
            else:
                lname = ''
            partner_name.partner_name = (str(fname)+' '+str(mname)+' '+str(lname)).title()

    def website_form_input_filter(self, request, values):
        self = self.sudo().with_context(lang='en_US')
        print('mmmmmmmmmmmmmmmm',values)
        if 'en_first_name' and 'en_sec_name' and 'en_last_name' in values:
            values['partner_name'] = values['en_first_name'] +' '+ values['en_sec_name'] +' '+ values['en_last_name']
            applicant_job = self.env['hr.job'].sudo().search([('id', '=', values['job_id'])]).name if 'job_id' in values else False
            name = '%s - %s' % (values['partner_name'], applicant_job) if applicant_job else _("%s's Application", values['partner_name'])
            values.setdefault('name', name)
        if values.get('job_id'):
            stage = self.env['hr.recruitment.stage'].sudo().search([
                ('fold', '=', False),
                '|', ('job_ids', '=', False), ('job_ids', '=', values['job_id']),
            ], order='sequence asc', limit=1)
            if stage:
                values['stage_id'] = stage.id
        return values





    @api.model
    def get_degree_id_selection(self):
        self = self.sudo()
        all_degree_ids = self.env['hr.recruitment.degree'].search([])
        return [(d.id,d.name) for d in all_degree_ids]


    @api.model
    def get_nationality_id_selection(self):
        self = self.sudo()
        all_degree_ids = self.env['res.country'].search([])
        return [(d.id,d.name) for d in all_degree_ids]

    @api.onchange('birthdate')
    def onchange_birthdate(self):
        if self.birthdate:
            if 'age' in self:
                today = fields.Date.today()
                if today >= self.birthdate:
                    age = (today - self.birthdate).days / 365.2425
                    self['age'] = age
                    
                    
    
    
    @api.model
    def create(self, values):
        # Add code here
        res = super(HrApplicant, self).create(values)
        res.onchange_birthdate()
        return res
    
    
    
    def fields_view_get(self, view_id=None, view_type='tree', toolbar=False, submenu=False):
        res = super(HrApplicant, self).fields_view_get(view_id=view_id, view_type=view_type,toolbar=toolbar, submenu=submenu)
        if view_type == 'form':
            if 'age' in self:
                doc = etree.XML(res['arch'])
                nodes = doc.xpath("//field[@name='age']")
                if nodes:
                    for node in nodes:
                        node.set('readonly', '1')
                        modifiers = json.loads(node.get("modifiers"))
                        modifiers['readonly'] = True
                        node.set("modifiers", json.dumps(modifiers))
                        node.set('force_save', '1')
                    res['arch'] = etree.tostring(doc)
        return res




    def create_employee_from_applicant(self):
        action = super().create_employee_from_applicant()
        ctx = action['context']
        if bool(ctx) and isinstance(ctx,dict):
            ctx.update({
               'default_en_level':self.en_level,
               'default_ar_level':self.ar_level,
               'default_experience_years_no':self.experience_years_no,
               'default_birthday':self.birthdate,
               'default_emp_fname':self.en_first_name,
               'default_emp_mname':self.en_sec_name,
               'default_emp_lname':self.en_last_name,
            })
            if 'country_id' in self:
                print(4444444444)
                ctx.update({'default_country_id':self.country_id.id})
            if 'marital_status' in self:
                ctx.update({'default_marital':self.marital_status})
        action['context'] = ctx
        return action


