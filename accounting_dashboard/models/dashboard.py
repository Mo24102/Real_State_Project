from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class AccountingDashboard(models.AbstractModel):
    _name = 'accounting.dashboard'
    _description = 'Accounting Dashboard'

    def _account_ids(self, account_types):
        return self.env['account.account'].search([
            ('company_id', '=', self.env.company.id),
            ('account_type', 'in', account_types),
        ]).ids

    def _grouped_balances(self, account_ids, date_from=None, date_to=None,
                          groupby=None):
        if not account_ids:
            return []
        domain = [
            ('company_id', '=', self.env.company.id),
            ('account_id', 'in', account_ids),
            ('move_id.state', '=', 'posted'),
        ]
        if date_from:
            domain.append(('date', '>=', date_from))
        if date_to:
            domain.append(('date', '<=', date_to))
        return self.env['account.move.line'].read_group(
            domain,
            ['balance:sum', 'amount_residual:sum'],
            groupby or [],
            lazy=False,
        )

    def _balance(self, account_ids, date_from=None, date_to=None):
        groups = self._grouped_balances(
            account_ids, date_from=date_from, date_to=date_to
        )
        return groups[0]['balance'] if groups else 0.0

    def _outstanding(self, account_ids, operator, today):
        if not account_ids:
            return {'total': 0.0, 'current': 0.0, 'overdue': 0.0}
        domain = [
            ('company_id', '=', self.env.company.id),
            ('account_id', 'in', account_ids),
            ('move_id.state', '=', 'posted'),
            ('amount_residual', '!=', 0),
        ]
        move_lines = self.env['account.move.line']
        total_groups = move_lines.read_group(
            domain, ['amount_residual:sum'], [], lazy=False
        )
        total = total_groups[0]['amount_residual'] if total_groups else 0.0
        overdue_groups = move_lines.read_group(
            domain + [('date_maturity', '<', today)],
            ['amount_residual:sum'],
            [],
            lazy=False,
        )
        overdue = overdue_groups[0]['amount_residual'] if overdue_groups else 0.0
        if operator == 'payable':
            total = -total
            overdue = -overdue
        return {
            'total': total,
            'overdue': overdue,
            'current': total - overdue,
        }

    @api.model
    def get_dashboard_data(self, date_from=None, date_to=None):
        today = fields.Date.context_today(self)
        date_from = fields.Date.to_date(date_from) if date_from else today.replace(
            day=1, month=1
        )
        date_to = fields.Date.to_date(date_to) if date_to else today
        if not date_from or not date_to or date_from > date_to:
            raise ValidationError(_('The start date must be on or before the end date.'))

        revenue_accounts = self._account_ids(['income', 'income_other'])
        expense_accounts = self._account_ids([
            'expense', 'expense_depreciation', 'expense_direct_cost',
        ])
        receivable_accounts = self._account_ids(['asset_receivable'])
        payable_accounts = self._account_ids(['liability_payable'])
        cash_accounts = self._account_ids(['asset_cash'])

        revenue = -self._balance(revenue_accounts, date_from, date_to)
        expenses = self._balance(expense_accounts, date_from, date_to)
        receivables = self._outstanding(receivable_accounts, 'receivable', today)
        payables = self._outstanding(payable_accounts, 'payable', today)
        cash = self._balance(cash_accounts)

        chart_from = today.replace(day=1) - relativedelta(months=11)
        chart_domain_groups = []
        for account_ids, sign in ((revenue_accounts, -1), (expense_accounts, 1)):
            grouped = self._grouped_balances(
                account_ids,
                date_from=chart_from,
                date_to=today,
                groupby=['date:month'],
            )
            chart_domain_groups.append({
                group['__range']['date:month']['from'][:7]: sign * group['balance']
                for group in grouped
                if group.get('__range', {}).get('date:month', {}).get('from')
            })

        monthly = []
        for offset in range(12):
            month = chart_from + relativedelta(months=offset)
            key = month.strftime('%Y-%m')
            monthly.append({
                'label': month.strftime('%b %y'),
                'revenue': chart_domain_groups[0].get(key, 0.0),
                'expenses': chart_domain_groups[1].get(key, 0.0),
            })

        move_model = self.env['account.move']
        move_domain = [
            ('company_id', '=', self.env.company.id),
            ('state', '=', 'posted'),
            ('date', '>=', date_from),
            ('date', '<=', date_to),
        ]
        invoices = move_model.search_count(move_domain + [
            ('move_type', '=', 'out_invoice'),
        ])
        bills = move_model.search_count(move_domain + [
            ('move_type', '=', 'in_invoice'),
        ])
        overdue_invoices = move_model.search_count([
            ('company_id', '=', self.env.company.id),
            ('state', '=', 'posted'),
            ('move_type', '=', 'out_invoice'),
            ('payment_state', 'not in', ['paid', 'reversed']),
            ('invoice_date_due', '<', today),
        ])
        overdue_bills = move_model.search_count([
            ('company_id', '=', self.env.company.id),
            ('state', '=', 'posted'),
            ('move_type', '=', 'in_invoice'),
            ('payment_state', 'not in', ['paid', 'reversed']),
            ('invoice_date_due', '<', today),
        ])

        currency = self.env.company.currency_id
        return {
            'date_from': fields.Date.to_string(date_from),
            'date_to': fields.Date.to_string(date_to),
            'today': fields.Date.to_string(today),
            'revenue': revenue,
            'expenses': expenses,
            'profit': revenue - expenses,
            'margin': (revenue - expenses) / revenue * 100 if revenue else 0.0,
            'receivables': receivables,
            'payables': payables,
            'cash': cash,
            'monthly': monthly,
            'invoice_count': invoices,
            'bill_count': bills,
            'overdue_invoice_count': overdue_invoices,
            'overdue_bill_count': overdue_bills,
            'currency_symbol': currency.symbol,
            'currency_position': currency.position,
            'currency_digits': currency.decimal_places,
            'has_accounting_data': any(
                month['revenue'] or month['expenses'] for month in monthly
            ),
        }
