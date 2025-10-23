
from odoo import fields, models, api
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    # 1st task create invoice
    def action_create_invoice(self):
        for line in self.order_line:
            if line.product_uom_qty > line.qty_invoiced:
                qty_to_invoice=line.product_uom_qty - line.qty_invoiced

                # line.qty_invoiced != line.product_uom_qty
                invoice_vals = {
                    'move_type': 'out_invoice',
                    'partner_id': self.partner_id.id,
                    # 'invoice_ids':self.sale_line_ids.id,

                    # 'invoice_count': self.invoice_count,
                    'invoice_origin': self.name,
                    # 'invoice_line_ids': [],
                    # 'quantity': self.qty_to_invoice,
                    'invoice_line_ids': [
                        (0, 0, {
                            'name': line.name,
                            'quantity': qty_to_invoice,
                            'price_unit': line.price_unit,
                            'product_id': line.product_id.id,
                            'sale_line_ids': [(6, 0, [line.id])],
                            # 'invoice_ids': line.sale_line_ids,
                            'account_id': line.product_id.categ_id.property_account_income_categ_id.id,
                        })
                    ]
                }
                invoice = self.env['account.move'].create(invoice_vals)
                # invoices += invoice
                return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': invoice.id,
             }
        # else:
        #      # return
        #      raise UserError("You have to create another Sale order line then create invoice again .")
               #          'type': 'ir.actions.act_window',
               #          'res_model': 'account.move',
               #          'view_mode': 'list,form',
               #          # 'domain': [('id', 'in', invoice.id)],
               #          'res_id':invoice.id,
               #
               #      }
            # if invoice:
            #     if len(invoice) == 1:
            #         # Open the single invoice in form view
            #         return {
            #             'type': 'ir.actions.act_window',
            #             'res_model': 'account.move',
            #             'view_mode': 'form',
            #             'res_id': invoice.id,
            #         }
            #     else:
            #         # Open all invoices in tree view
            #         return {
            #             'type': 'ir.actions.act_window',
            #             'res_model': 'account.move',
            #             'view_mode': 'tree,form',
            #             'domain': [('id', 'in', invoice.ids)],
            #         }
            #



    def invoice_delete_wizard(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Delete Invoices',
            'res_model': 'delete.invoice',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_sale_id': self.id,
                'default_invoice_ids': self.invoice_ids.ids,
            },
        }
    def credit_note_wizard(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Credit Note Button',
            'res_model': 'credit.note.button',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_sale_id': self.id,
                'default_invoice_ids': self.invoice_ids.ids,
            },
        }


    # def tax_totals_summary(self):
    #   result = super()._get_tax_totals_summary()
    #   a=1
    #   return result




# 3rd Delete All invoices of specific sale order


# 4th Delete specific invoice and add rainbowman effect
class CreditNote(models.Model):
    _inherit = "account.move"

    def action_delete(self):
        super().unlink()
        return {
            'effect': {
                'fadeout': 'slow',
                'message': "Invoice Deleted Successfully",
                'type': 'rainbow_man',
            },
            'type': 'ir.actions.client',
            'tag': 'reload',
        }


class DeleteInvoiceButton(models.TransientModel):
    _name = "delete.invoice"

    sale_id = fields.Many2one('sale.order', string="Sale Order")
    invoice_ids = fields.Many2many('account.move', string="Invoices")

    def action_delete_button(self):
        if not self.invoice_ids:
            raise UserError("Please Select atleast one invoice .")
        for inv in self.invoice_ids:
            if inv.state == 'posted':
                inv.button_draft()
            inv.unlink()
        return {'type': 'ir.actions.act_window_close'}

class CreditNoteButton(models.TransientModel):
    _name = "credit.note.button"

    sale_id = fields.Many2one('sale.order', string="Sale Order")
    invoice_ids = fields.Many2many('account.move', string="Invoices")

    def action_create_credit_note(self):
        invoice = self.invoice_ids.filtered(
            lambda inv: inv.move_type == 'out_invoice' and inv.state == 'posted'
        )
        if not invoice:
            return False
        credit_note = invoice.copy({
            'move_type': 'out_refund',
            'invoice_origin': invoice.name,
            'ref': "Credit Note for {self.name}",
            # 'date': fields.Date
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move.reversal',
            'view_mode': 'form',
            'context': {
                'active_model': 'account.move',
                'active_ids': invoice.ids,
            },
            'target': 'new',
        }





class AccountTax(models.Model):
    _inherit = 'account.tax'

    def _get_tax_totals_summary(self, base_lines, currency, company, cash_rounding=None):
        res = super()._get_tax_totals_summary(base_lines, currency, company, cash_rounding=cash_rounding)
        res['subtotals'][0]['name'] = "Subtotal"
        res['subtotals'][0]['base_amount_currency'] +=100


        return res