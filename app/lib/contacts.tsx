'use client';

import { FormEvent, useState } from 'react';

import { api } from './api';
import type { Contact } from './types';
import { Field, Page, Problem, Table } from './ui';
import { useAction, useRecords, useWorkspace } from './workspace';

export function Contacts({ kind }: { kind: 'customer' | 'vendor' }) {
    const { organization } = useWorkspace();
    const { data, error, reload } = useRecords<[Contact[]]>([`/${kind}s`]);
    const [open, setOpen] = useState(false);
    const save = useAction();
    const vendor = kind === 'vendor';

    const submit = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const values = Object.fromEntries(
            Array.from(new FormData(event.currentTarget)).map(([key, value]) => [key, value || null]),
        );
        if (await save.run(() => api(`/${kind}s`, { ...values, organization_id: organization.id }))) {
            setOpen(false);
            reload();
        }
    };

    return (
        <Page
            title={vendor ? 'Vendors' : 'Customers'}
            action={!open && <button className="primary" onClick={() => setOpen(true)}>New {kind}</button>}
        >
            {open && (
                <form className="panel" onSubmit={submit}>
                    <div className="fields">
                        <Field label="Name" name="name" required autoFocus maxLength={255} />
                        <Field label="Email" name="email" type="email" />
                        <Field label="Phone" name="phone" maxLength={50} />
                        <Field label="Address" name="address" maxLength={500} />
                        {vendor && <Field label="GST number" name="gst_number" maxLength={100} />}
                    </div>
                    <Problem>{save.error}</Problem>
                    <div className="actions">
                        <button className="primary" disabled={save.busy}>Save {kind}</button>
                        <button type="button" onClick={() => setOpen(false)}>Close</button>
                    </div>
                </form>
            )}
            <Table
                rows={data?.[0]}
                error={error}
                empty={`No ${kind}s yet. Add your first one.`}
                columns={[
                    { name: 'Name', show: (c) => c.name },
                    { name: 'Email', show: (c) => c.email },
                    { name: 'Phone', show: (c) => c.phone },
                    { name: 'Address', show: (c) => c.address },
                    ...(vendor ? [{ name: 'GST number', show: (c: Contact) => c.gst_number }] : []),
                ]}
            />
        </Page>
    );
}
