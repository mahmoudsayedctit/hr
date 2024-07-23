# -*- coding: utf-8 -*-
# from odoo import http


# class JournalEntryLoanPartner(http.Controller):
#     @http.route('/journal_entry_loan_partner/journal_entry_loan_partner', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/journal_entry_loan_partner/journal_entry_loan_partner/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('journal_entry_loan_partner.listing', {
#             'root': '/journal_entry_loan_partner/journal_entry_loan_partner',
#             'objects': http.request.env['journal_entry_loan_partner.journal_entry_loan_partner'].search([]),
#         })

#     @http.route('/journal_entry_loan_partner/journal_entry_loan_partner/objects/<model("journal_entry_loan_partner.journal_entry_loan_partner"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('journal_entry_loan_partner.object', {
#             'object': obj
#         })
