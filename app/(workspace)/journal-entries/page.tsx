'use client';

import { FormEvent, useState } from 'react';

import { api, day, isoDay, money } from '../../lib/api';
import type { Account, JournalEntry } from '../../lib/types';
import { Field, Page, Problem } from '../../lib/ui';
import { useAction, useRecords, useWorkspace } from '../../lib/workspace';

export default function JournalPage() {
    const { organization } = useWorkspace();
    const { data, error, reload } = useRecords<[JournalEntry[], Account[]]>(['/journal-entries', '/accounts']);
    const [open, setOpen] = useState(false);
    const save = useAction();
    const change = useAction();
    const entries = data?.[0];
    const accounts = data?.[1] ?? [];
    const names = new Map(accounts.map((a) => [a.id, `${a.code} ${a.name}`]));
    const sources = new Set(entries?.map((e) => e.source));

    const submit = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const form = Object.fromEntries(new FormData(event.currentTarget));
        const body = {
            organization_id: organization.id,
            entry_date: form.entry_date,
            description: form.description,
            lines: [
                { account_id: Number(form.debit), debit: form.amount },
                { account_id: Number(form.credit), credit: form.amount },
            ],
        };
        if (await save.run(() => api('/journal-entries', body))) {
            setOpen(false);
            reload();
        }
    };

    const reverse = async (entry: JournalEntry) => {
        if (!window.confirm(`Add an entry that reverses "${entry.description}"?`)) return;
        if (await change.run(() => api(`/journal-entries/${entry.id}/reverse`, {}))) reload();
    };

    const options = accounts.map((a) => <option key={a.id} value={a.id}>{names.get(a.id)}</option>);
    return (
        <Page
            title="Journal"
            action={!open && accounts.length > 0 && <button className="primary" onClick={() => setOpen(true)}>New entry</button>}
        >
            {open && (
                <form className="panel" onSubmit={submit}>
                    <div className="fields">
                        <Field label="Date" name="entry_date" type="date" required defaultValue={isoDay()} />
                        <Field label="Description" name="description" required maxLength={255} />
                        <Field label="Debit account" name="debit">{options}</Field>
                        <Field label="Credit account" name="credit" defaultValue={accounts[1]?.id}>{options}</Field>
                        <Field label="Amount" name="amount" type="number" required min="0.01" step="0.01" />
                    </div>
                    <Problem>{save.error}</Problem>
                    <div className="actions">
                        <button className="primary" disabled={save.busy}>Save entry</button>
                        <button type="button" onClick={() => setOpen(false)}>Close</button>
                    </div>
                </form>
            )}
            <Problem>{error || change.error}</Problem>
            {!entries && !error && <p className="muted">Loading</p>}
            {entries?.length === 0 && <p className="empty">No entries yet. Issued invoices and payments appear here by themselves.</p>}
            {entries && entries.length > 0 && (
                <div className="table-wrap" tabIndex={0}>
                    <table>
                        <thead>
                            <tr><th>Date</th><th>Description and accounts</th><th className="num">Debit</th><th className="num">Credit</th><th>Actions</th></tr>
                        </thead>
                        {entries.map((entry) => (
                            <tbody key={entry.id} className="entry">
                                <tr>
                                    <td>{day(entry.entry_date)}</td>
                                    <td>{entry.description}</td>
                                    <td /><td />
                                    <td>
                                        {entry.source === 'manual' && !sources.has(`reversal:${entry.id}`) && (
                                            <button className="link" disabled={change.busy} onClick={() => reverse(entry)}>Reverse</button>
                                        )}
                                    </td>
                                </tr>
                                {entry.lines.map((line) => (
                                    <tr key={line.id} className="muted">
                                        <td />
                                        <td>{names.get(line.account_id)}</td>
                                        <td className="num">{Number(line.debit) ? money(line.debit) : ''}</td>
                                        <td className="num">{Number(line.credit) ? money(line.credit) : ''}</td>
                                        <td />
                                    </tr>
                                ))}
                            </tbody>
                        ))}
                    </table>
                </div>
            )}
        </Page>
    );
}
