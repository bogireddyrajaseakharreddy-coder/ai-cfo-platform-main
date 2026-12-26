'use client';

import { FormEvent, useState } from 'react';

import { api, money } from '../../lib/api';
import type { Account } from '../../lib/types';
import { Field, Page, Problem, Table } from '../../lib/ui';
import { useAction, useRecords, useWorkspace } from '../../lib/workspace';

export default function AccountsPage() {
    const { organization } = useWorkspace();
    const { data, error, reload } = useRecords<[Account[]]>(['/accounts']);
    const [open, setOpen] = useState(false);
    const save = useAction();

    const submit = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const form = Object.fromEntries(new FormData(event.currentTarget));
        if (await save.run(() => api('/accounts', { ...form, organization_id: organization.id }))) {
            setOpen(false);
            reload();
        }
    };

    return (
        <Page title="Accounts" action={!open && <button className="primary" onClick={() => setOpen(true)}>New account</button>}>
            {open && (
                <form className="panel" onSubmit={submit}>
                    <div className="fields">
                        <Field label="Code" name="code" required autoFocus maxLength={20} />
                        <Field label="Name" name="name" required maxLength={255} />
                        <Field label="Type" name="type">
                            {['Asset', 'Liability', 'Equity', 'Revenue', 'Expense'].map((t) => <option key={t}>{t}</option>)}
                        </Field>
                    </div>
                    <Problem>{save.error}</Problem>
                    <div className="actions">
                        <button className="primary" disabled={save.busy}>Save account</button>
                        <button type="button" onClick={() => setOpen(false)}>Close</button>
                    </div>
                </form>
            )}
            <Table
                rows={data?.[0]}
                error={error}
                empty="No accounts."
                columns={[
                    { name: 'Code', show: (a) => a.code },
                    { name: 'Name', show: (a) => a.name },
                    { name: 'Type', show: (a) => a.type },
                    { name: 'Balance', number: true, show: (a) => money(a.balance) },
                ]}
            />
        </Page>
    );
}
