/** @odoo-module **/

import { Component, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

class AccountingDashboard extends Component {
    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.requestNumber = 0;
        const today = new Date();
        this.state = useState({
            preset: "this_year",
            date_from: this.toDateInput(new Date(today.getFullYear(), 0, 1)),
            date_to: this.toDateInput(today),
            loading: false,
            error: "",
            monthly: [],
        });
        this.loadData();
    }

    toDateInput(date) {
        const month = `${date.getMonth() + 1}`.padStart(2, "0");
        const day = `${date.getDate()}`.padStart(2, "0");
        return `${date.getFullYear()}-${month}-${day}`;
    }

    async onPresetChange(event) {
        this.state.preset = event.target.value;
        const today = new Date();
        const startOfMonth = new Date(today.getFullYear(), today.getMonth(), 1);
        switch (event.target.value) {
            case "this_month":
                this.state.date_from = this.toDateInput(startOfMonth);
                this.state.date_to = this.toDateInput(today);
                break;
            case "last_month": {
                const lastMonth = new Date(today.getFullYear(), today.getMonth() - 1, 1);
                this.state.date_from = this.toDateInput(lastMonth);
                this.state.date_to = this.toDateInput(
                    new Date(today.getFullYear(), today.getMonth(), 0)
                );
                break;
            }
            case "last_12_months":
                this.state.date_from = this.toDateInput(
                    new Date(today.getFullYear(), today.getMonth() - 11, 1)
                );
                this.state.date_to = this.toDateInput(today);
                break;
            case "this_year":
                this.state.date_from = this.toDateInput(
                    new Date(today.getFullYear(), 0, 1)
                );
                this.state.date_to = this.toDateInput(today);
                break;
            default:
                return;
        }
        await this.loadData();
    }

    async onDateChange(event) {
        this.state[event.target.name] = event.target.value;
        this.state.preset = "custom";
        await this.loadData();
    }

    async loadData() {
        const requestNumber = ++this.requestNumber;
        if (!this.state.date_from || !this.state.date_to) {
            this.state.error = "Select both a start date and an end date.";
            this.state.loading = false;
            return;
        }
        if (this.state.date_from > this.state.date_to) {
            this.state.error = "Start date must be on or before end date.";
            this.state.loading = false;
            return;
        }
        this.state.loading = true;
        this.state.error = "";
        try {
            const data = await this.orm.call(
                "accounting.dashboard",
                "get_dashboard_data",
                [],
                {
                    date_from: this.state.date_from,
                    date_to: this.state.date_to,
                }
            );
            if (requestNumber === this.requestNumber) {
                Object.assign(this.state, data);
            }
        } catch (error) {
            if (requestNumber === this.requestNumber) {
                this.state.error = error.message || "Unable to load accounting data.";
                this.notification.add(this.state.error, { type: "danger" });
            }
        } finally {
            if (requestNumber === this.requestNumber) {
                this.state.loading = false;
            }
        }
    }

    formatAmount(value) {
        const amount = new Intl.NumberFormat(undefined, {
            minimumFractionDigits: this.state.currency_digits ?? 2,
            maximumFractionDigits: this.state.currency_digits ?? 2,
        }).format(value || 0);
        const symbol = this.state.currency_symbol || "";
        return this.state.currency_position === "before"
            ? `${symbol}${amount}`
            : `${amount}${symbol ? ` ${symbol}` : ""}`;
    }

    get chartMaximum() {
        return Math.max(
            1,
            ...(this.state.monthly || []).flatMap((month) => [
                Math.abs(month.revenue),
                Math.abs(month.expenses),
            ])
        );
    }

    barWidth(value) {
        return `${Math.max(0, (Math.abs(value) / this.chartMaximum) * 100)}%`;
    }
}

AccountingDashboard.template = "accounting_dashboard.Dashboard";

registry.category("actions").add("accounting_dashboard", AccountingDashboard);
