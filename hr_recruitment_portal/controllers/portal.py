# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

import binascii

from odoo import fields, http, SUPERUSER_ID, _
from odoo.exceptions import AccessError, MissingError, ValidationError
from odoo.fields import Command
from odoo.http import request

from odoo.addons.payment.controllers import portal as payment_portal
from odoo.addons.payment import utils as payment_utils
from odoo.addons.portal.controllers.mail import _message_post_helper
from odoo.addons.portal.controllers import portal
from odoo.addons.portal.controllers.portal import pager as portal_pager, get_records_pager


class ApplicantPortal(portal.CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        partner = request.env.user.partner_id

        Applicant = request.env['hr.applicant']
        if 'applications_count' in counters:
            values['applications_count'] = Applicant.search_count(self._prepare_application_domain()) \
                if Applicant.check_access_rights('read', raise_exception=False) else 0

        return values

    def _prepare_application_domain(self):
        curr_user = request.env.user
        return [
            ('applicant_user_id','=',curr_user.id),
            ('stage_id.available_in_portal', '=', True),
        ]


    def _get_application_searchbar_sortings(self):
        return {
            'date': {'label': _('Offer Date'), 'order': 'create_date desc'},
            'job': {'label': _('Job Position'), 'order': 'job_id'},
            'stage': {'label': _('Stage'), 'order': 'stage_id'},
        }

    @http.route(['/my/apps', '/my/apps/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_applications(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id
        Applicant = request.env['hr.applicant']

        domain = self._prepare_application_domain()

        searchbar_sortings = self._get_application_searchbar_sortings()

        # default sortby order
        if not sortby:
            sortby = 'stage'
        sort_order = searchbar_sortings[sortby]['order']

        if date_begin and date_end:
            domain += [('create_date', '>', date_begin), ('create_date', '<=', date_end)]

        # count for pager
        applications_count = Applicant.search_count(domain)
        # make pager
        pager = portal_pager(
            url="/my/apps",
            url_args={'date_begin': date_begin, 'date_end': date_end, 'sortby': sortby},
            total=applications_count,
            page=page,
            step=self._items_per_page
        )
        # search the count to display, according to the pager data
        applications = Applicant.search(domain, order=sort_order, limit=self._items_per_page, offset=pager['offset'])
        request.session['my_applications_history'] = applications.ids[:100]
        print('ddddddddddddd', applications)

        values.update({
            'date': date_begin,
            'applications': applications.sudo(),
            'page_name': 'application',
            'pager': pager,
            'default_url': '/my/apps',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
        })
        return request.render("hr_recruitment_portal.portal_my_applications", values)

    @http.route(['/my/apps/<int:app_id>'], type='http', auth="public", website=True)
    def portal_app_page(self, app_id, report_type=None, access_token=None, message=False, download=False, **kw):
        try:
            app_sudo = self._document_check_access('hr.applicant', app_id, access_token=access_token)
        except (AccessError, MissingError):
            return request.redirect('/my')

        if report_type in ('html', 'pdf', 'text'):
            return self._show_report(model=app_sudo, report_type=report_type, report_ref='hr_recruitment_portal.job_offer_main_report_id', download=download)

        # use sudo to allow accessing/viewing orders for public user
        # only if he knows the private token
        # Log only once a day
        if app_sudo:
            # store the date as a string in the session to allow serialization
            now = fields.Date.today().isoformat()
            session_obj_date = request.session.get('view_app_%s' % app_sudo.id)
            if session_obj_date != now and request.env.user.share and access_token:
                request.session['view_app_%s' % app_sudo.id] = now
                body = _('Application viewed by Applicant %s', app_sudo.partner_name)
                _message_post_helper(
                    "hr.applicant",
                    app_sudo.id,
                    body,
                    token=app_sudo.access_token,
                    message_type="notification",
                    subtype_xmlid="mail.mt_note",
                    partner_ids=app_sudo.user_id.sudo().partner_id.ids,
                )

        values = {
            'app_order': app_sudo,
            'message': message,
            'page_name': 'application',
            'token': access_token,
            'bootstrap_formatting': True,
            'partner_id': app_sudo.partner_id.id,
            'report_type': 'html',
            'action': app_sudo._get_portal_return_action(),
        }
        if app_sudo.company_id:
            values['res_company'] = app_sudo.company_id

        if app_sudo.stage_id.state == 'show_portal':
            history = request.session.get('my_applications_history', [])
            values.update(get_records_pager(history, app_sudo))
            print('values',values)

        return request.render('hr_recruitment_portal.applicant_portal_template', values)

    @http.route(['/my/apps/<int:app_id>/accept'], type='json', auth="public", website=True)
    def portal_app_accept(self, app_id, access_token=None, name=None, signature=None):
        print('access_token', access_token)
        # get from query string if not on json param
        access_token = access_token or request.httprequest.args.get('access_token')
        try:
            app_sudo = self._document_check_access('hr.applicant', app_id, access_token=access_token)
            print('yessssssssssssssssss',app_id)
        except (AccessError, MissingError):
            return {'error': _('Invalid order.')}

        if not app_sudo.has_to_be_signed():
            return {'error': _('The application is not in a state requiring applicant signature.')}
        if not signature:
            return {'error': _('Signature is missing.')}

        try:
            app_sudo.write({
                'signed_by': name,
                'signed_on': fields.Datetime.now(),
                'signature': signature,
            })
            request.env.cr.commit()
        except (TypeError, binascii.Error) as e:
            return {'error': _('Invalid signature data.')}
        print('apppppppwwwwwwwwwwww',app_sudo)
        app_sudo.sudo().with_context(to_update_stage_key='is_accept_state').action_update_stage()

        pdf = request.env['ir.actions.report'].sudo()._render_qweb_pdf('hr_recruitment_portal.job_offer_main_report_id', [app_sudo.id])[0]

        _message_post_helper(
            'hr.applicant', app_sudo.id, _('Application signed by %s') % (name,),
            attachments=[('%s.pdf' % app_sudo.name, pdf)],
            **({'token': access_token} if access_token else {}))

        query_string = '&message=sign_ok'
        return {
            'force_refresh': True,
            'redirect_url': app_sudo.get_portal_url(query_string=query_string),
        }



    @http.route(['/my/apps/<int:app_id>/decline'], type='http', auth="public", methods=['POST'], website=True)
    def decline_app(self, app_id, access_token=None, **post):
        print('app_idapp_idapp_idapp_idapp_id',app_id)
        try:
            app_sudo = self._document_check_access('hr.applicant', app_id, access_token=access_token)
        except (AccessError, MissingError):
            return request.redirect('/my')

        message = post.get('decline_message')
        print('messagemessagemessagemessage',message)

        query_string = False
        if app_sudo.has_to_be_signed() and message:
            app_sudo.with_context(to_update_stage_key='is_reject_state').action_update_stage()
            app_sudo.write({
                'reject_reason':message,
            })
            _message_post_helper('hr.applicant', app_id, message, **{'token': access_token} if access_token else {})
        else:
            query_string = "&message=cant_reject"

        return request.redirect(app_sudo.get_portal_url(query_string=query_string))
