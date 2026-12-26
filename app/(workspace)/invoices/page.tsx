'use client';

import Link from 'next/link';
import { FormEvent, useState } from 'react';

import { api, day, isoDay, money, words } from '../../lib/api';
import type { Contact, Invoice } from '../../lib/types';
import { Field, Page, Problem, Status, Table } from '../../lib/ui';
import { useAction, useRecords, useWorkspace } from '../../lib/workspace';

const METHODS = ['bank_transfer', 'cash', 'credit_card', 'cheque', 'upi', 'wallet', 'other'];
const LINE = { product_name: '', quantity: '1', unit_price: '', discount: '0', tax_rate: '0' };

export default function InvoicesPage() {
    const { organization } = useWorkspace();
    const { data, error, reload } = useRecords<[Invoice[], Contact[]]>(['/invoices', '/customers']);
    const [open, setOpen] = useState(false);
    const [paying, setPaying] = useState<Invoice | null>(null);
    const [lines, setLines] = useState([LINE]);
    const save = useAction();
    const change = useAction();
    const customers = data?.[1] ?? [];
    const names = new Map(customers.map((c) => [c.id, c.name]));

    const edit = (index: number, field: string, value: string) =>
        setLines((all) => all.map((line, i) => (i === index ? { ...line, [field]: value } : line)));

    const submit = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const form = Object.fromEntries(new FormData(event.currentTarget));
        const body = {
            organization_id: organization.id,
            customer_id: Number(form.customer_id),
            invoice_date: form.invoice_date,
            due_date: form.due_date,
            invoice_number: form.invoice_number || null,
            items: lines,
        };
        if (await save.run(() => api('/invoices', body))) {
            setOpen(false);
            setLines([LINE]);
            reload();
        }
    };

    const act = async (invoice: Invoice, action: 'send' | 'cancel') => {
        if (action === 'cancel' && !window.confirm(`Cancel ${invoice.invoice_number}? This cannot be undone.`)) return;
        if (await change.run(() => api(`/invoices/${invoice.id}/${action}`, {}))) reload();
    };

    const pay = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const form = Object.fromEntries(new FormData(event.currentTarget));
        if (await save.run(() => api('/payments', { ...form, invoice_id: paying!.id }))) {
            setPaying(null);
            reload();
        }
    };

    const idle = !open && !paying;
    return (
        <Page
            title="Invoices"
            action={idle && customers.length > 0 && <button className="primary" onClick={() => setOpen(true)}>New invoice</button>}
        >
            {open && (
                <form className="panel" onSubmit={submit}>
                    <div className="fields">
                        <Field label="Customer" name="customer_id" required>
                            {customers.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                        </Field>
                        <Field label="Invoice number (optional)" name="invoice_number" maxLength={50} />
                        <Field label="Invoice date" name="invoice_date" type="date" required defaultValue={isoDay()} />
                        <Field label="Due date" name="due_date" type="date" required defaultValue={isoDay(30)} />
                    </div>
                    {lines.map((line, i) => (
                        <fieldset className="line" key={i}>
                            <legend>Line {i + 1}</legend>
                            <Field label="Item" required maxLength={100} value={line.product_name} onChange={(e: any) => edit(i, 'product_name', e.target.value)} />
                            <Field label="Quantity" type="number" required min="0.01" step="0.01" value={line.quantity} onChange={(e: any) => edit(i, 'quantity', e.target.value)} />
                            <Field label="Unit price" type="number" required min="0" step="0.01" value={line.unit_price} onChange={(e: any) => edit(i, 'unit_price', e.target.value)} />
                            <Field label="Discount" type="number" required min="0" step="0.01" value={line.discount} onChange={(e: any) => edit(i, 'discount', e.target.value)} />
                            <Field label="Tax %" type="number" required min="0" max="100" step="0.01" value={line.tax_rate} onChange={(e: any) => edit(i, 'tax_rate', e.target.value)} />
                        </fieldset>
                    ))}
                    <div className="actions">
                        <button type="button" onClick={() => setLines((all) => [...all, LINE])}>Add line</button>
                        {lines.length > 1 && <button type="button" onClick={() => setLines((all) => all.slice(0, -1))}>Remove last line</button>}
                    </div>
                    <Problem>{save.error}</Problem>
                    <div className="actions">
                        <button className="primary" disabled={save.busy}>Save draft</button>
                        <button type="button" onClick={() => setOpen(false)}>Close</button>
                    </div>
                </form>
            )}
            {paying && (
                <form className="panel" onSubmit={pay}>
                    <h2>Payment for {paying.invoice_number}</h2>
                    <div className="fields">
                        <Field label="Amount" name="amount" type="number" required autoFocus min="0.01" max={paying.outstanding} step="0.01" defaultValue={paying.outstanding} />
                        <Field label="Date" name="payment_date" type="date" required defaultValue={isoDay()} />
                        <Field label="Method" name="payment_method">
                            {METHODS.map((m) => <option key={m} value={m}>{words(m)}</option>)}
                        </Field>
                    </div>
                    <Problem>{save.error}</Problem>
                    <div className="actions">
                        <button className="primary" disabled={save.busy}>Record payment</button>
                        <button type="button" onClick={() => setPaying(null)}>Close</button>
                    </div>
                </form>
            )}
            <Problem>{change.error}</Problem>
            {data && !customers.length ? (
                <p className="empty">An invoice needs a customer. <Link href="/customers">Add a customer</Link> first.</p>
            ) : (
                <Table
                    rows={data?.[0]}
                    error={error}
                    empty="No invoices yet."
                    columns={[
                        { name: 'Invoice', show: (i) => i.invoice_number },
                        { name: 'Customer', show: (i) => names.get(i.customer_id) },
                        { name: 'Date', show: (i) => day(i.invoice_date) },
                        { name: 'Due', show: (i) => day(i.due_date) },
                        { name: 'Status', show: (i) => <Status value={i.status} /> },
                        { name: 'Total', number: true, show: (i) => money(i.total) },
                        { name: 'Outstanding', number: true, show: (i) => money(i.outstanding) },
                        {
                            name: 'Actions',
                            show: (i) => idle && (
                                <span className="row-actions">
                                    {i.status === 'draft' && <button className="link" disabled={change.busy} onClick={() => act(i, 'send')}>Issue</button>}
                                    {Number(i.outstanding) > 0 && <button className="link" onClick={() => setPaying(i)}>Record payment</button>}
                                    {i.status !== 'cancelled' && Number(i.paid) === 0 && <button className="link" disabled={change.busy} onClick={() => act(i, 'cancel')}>Cancel</button>}
                                </span>
                            ),
                        },
                    ]}
                />
            )}
        </Page>
    );
}
