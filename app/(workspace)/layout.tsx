'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { FormEvent, ReactNode, useEffect, useState } from 'react';

import { ApiError, api, session } from '../lib/api';
import type { Organization, User } from '../lib/types';
import { Field, Problem } from '../lib/ui';
import { WorkspaceContext, signOut, useAction } from '../lib/workspace';

const PAGES = [
    ['/dashboard', 'Dashboard'],
    ['/invoices', 'Invoices'],
    ['/payments', 'Payments'],
    ['/customers', 'Customers'],
    ['/vendors', 'Vendors'],
    ['/accounts', 'Accounts'],
    ['/journal-entries', 'Journal'],
    ['/assistant', 'Assistant'],
];

export default function WorkspaceLayout({ children }: { children: ReactNode }) {
    const router = useRouter();
    const path = usePathname();
    const [user, setUser] = useState<User | null>(null);
    const [organizations, setOrganizations] = useState<Organization[]>([]);
    const [current, setCurrent] = useState<number | null>(null);
    const [adding, setAdding] = useState(false);
    const [error, setError] = useState('');
    const save = useAction();

    useEffect(() => {
        if (!session.get()) {
            router.replace('/');
            return;
        }
        Promise.all([api<User>('/users/me'), api<Organization[]>('/organizations')])
            .then(([me, mine]) => {
                const last = Number(localStorage.getItem('organization'));
                setOrganizations(mine);
                setCurrent(mine.find((o) => o.id === last)?.id ?? mine[0]?.id ?? null);
                setUser(me);
            })
            .catch((reason) => {
                if (reason instanceof ApiError && reason.status === 401) signOut();
                else setError(reason.message);
            });
    }, [router]);

    const choose = (id: number) => {
        localStorage.setItem('organization', String(id));
        setCurrent(id);
    };

    const create = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const name = new FormData(event.currentTarget).get('name');
        await save.run(async () => {
            const made = await api<Organization>('/organizations', { name });
            setOrganizations((all) => [...all, made]);
            choose(made.id);
            setAdding(false);
        });
    };

    if (error) return <main className="alone"><Problem>{error}</Problem></main>;
    if (!user) return <main className="alone"><p className="muted">Loading</p></main>;

    const organization = organizations.find((o) => o.id === current);
    if (!organization || adding) {
        return (
            <main className="alone">
                <form className="panel" onSubmit={create}>
                    <h1>{organization ? 'New organisation' : 'Set up your organisation'}</h1>
                    <p className="muted">It starts with a standard list of accounts.</p>
                    <Field label="Organisation name" name="name" required autoFocus maxLength={200} />
                    <Problem>{save.error}</Problem>
                    <div className="actions">
                        <button className="primary" disabled={save.busy}>Create organisation</button>
                        {organization
                            ? <button type="button" onClick={() => setAdding(false)}>Close</button>
                            : <button type="button" onClick={signOut}>Sign out</button>}
                    </div>
                </form>
            </main>
        );
    }

    return (
        <WorkspaceContext.Provider value={{ user, organization }}>
            <header className="top">
                <strong>AI CFO</strong>
                <select aria-label="Organisation" value={organization.id} onChange={(e) => choose(Number(e.target.value))}>
                    {organizations.map((o) => <option key={o.id} value={o.id}>{o.name}</option>)}
                </select>
                <button className="link" onClick={() => setAdding(true)}>New organisation</button>
                <span className="who">{user.full_name || user.email}</span>
                <button className="link" onClick={signOut}>Sign out</button>
            </header>
            <div className="body">
                <nav aria-label="Main">
                    {PAGES.map(([href, label]) => (
                        <Link key={href} href={href} aria-current={path === href ? 'page' : undefined}>{label}</Link>
                    ))}
                </nav>
                <main key={organization.id}>{children}</main>
            </div>
        </WorkspaceContext.Provider>
    );
}
