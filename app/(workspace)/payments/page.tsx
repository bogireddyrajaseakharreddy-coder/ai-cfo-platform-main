'use client';

import { api, day, money, words } from '../../lib/api';
import type { Invoice, Payment } from '../../lib/types';
import { Page, Problem, Status, Table } from '../../lib/ui';
import { useAction, useRecords } from '../../lib/workspace';

export default function PaymentsPage() {
    const { data, error, reload } = useRecords<[Payment[], Invoice[]]>(['/payments', '/invoices']);
    const change = useAction();
    const numbers = new Map(data?.[1].map((i) => [i.id, i.invoice_number]));

    const cancel = async (payment: Payment) => {
        if (!window.confirm(`Cancel ${payment.payment_number}? The invoice will be unpaid again.`)) return;
        if (await change.run(() => api(`/payments/${payment.id}/cancel`, {}))) reload();
    };

    return (
        <Page title="Payments">
            <Problem>{change.error}</Problem>
            <Table
                rows={data?.[0]}
                error={error}
                empty="No payments yet. Record one from the Invoices page."
                columns={[
                    { name: 'Payment', show: (p) => p.payment_number },
                    { name: 'Invoice', show: (p) => p.invoice_id && numbers.get(p.invoice_id) },
                    { name: 'Date', show: (p) => day(p.payment_date) },
                    { name: 'Method', show: (p) => words(p.payment_method) },
                    { name: 'Status', show: (p) => <Status value={p.status} /> },
                    { name: 'Amount', number: true, show: (p) => money(p.amount) },
                    {
                        name: 'Actions',
                        show: (p) => p.status === 'completed' && (
                            <button className="link" disabled={change.busy} onClick={() => cancel(p)}>Cancel</button>
                        ),
                    },
                ]}
            />
        </Page>
    );
}
