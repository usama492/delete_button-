# -*- coding: utf-8 -*-
# from odoo import http


# class OrmUsed(http.Controller):
#     @http.route('/orm_used/orm_used', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/orm_used/orm_used/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('orm_used.listing', {
#             'root': '/orm_used/orm_used',
#             'objects': http.request.env['orm_used.orm_used'].search([]),
#         })

#     @http.route('/orm_used/orm_used/objects/<model("orm_used.orm_used"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('orm_used.object', {
#             'object': obj
#         })

