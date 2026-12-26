'use client';

import Link from 'next/link';

import { day, money } from '../../lib/api';
import type { Contact, Invoice, Summary } from '../../lib/types';
import { Page, Problem, Status, Table } from '../../lib/ui';
import { useRecords } from '../../lib/workspace';

export default function DashboardPage() {
    const { data, error } = useRecords<[Summary, Invoice[], Contact[]]>(['/dashboard/summary', '/invoices', '/customers']);
    if (error) return <Problem>{error}</Problem>;
    const summary = data?.[0];
    const names = new Map(data?.[2].map((c) => [c.id, c.name]));
    const unpaid = data?.[1].filter((i) => Number(i.outstanding) > 0).sort((a, b) => a.due_date.localeCompare(b.due_date));
    const figure = (label: string, value?: string | number, bad = false) => (
        <div>
            <dt>{label}</dt>
            <dd className={bad ? 'bad' : ''}>{value === undefined ? '' : money(value)}</dd>
        </div>
    );
    return (
        <Page title="Dashboard">
            <dl className="figures">
                {figure('Cash and bank', summary?.cash_and_bank)}
                {figure('Sales before tax', summary?.sales)}
                {figure('Payments received', summary?.payments_received)}
                {figure('Owed to you', summary?.outstanding)}
                {figure('Overdue', summary?.overdue, Number(summary?.overdue) > 0)}
            </dl>
            <h2>Unpaid invoices</h2>
            <Table
                rows={unpaid}
                empty="Nothing is waiting to be paid."
                columns={[
                    { name: 'Invoice', show: (i) => i.invoice_number },
                    { name: 'Customer', show: (i) => names.get(i.customer_id) },
                    { name: 'Due', show: (i) => day(i.due_date) },
                    { name: 'Status', show: (i) => <Status value={i.status} /> },
                    { name: 'Outstanding', number: true, show: (i) => money(i.outstanding) },
                ]}
            />
            <p><Link href="/invoices">See all invoices</Link></p>
        </Page>
    );
}
