'use client';

import { useRouter } from 'next/navigation';
import { FormEvent, useEffect, useState } from 'react';

import { api, session } from './lib/api';
import { Field, Problem } from './lib/ui';

export default function SignInPage() {
    const router = useRouter();
    const [joining, setJoining] = useState(false);
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState('');

    useEffect(() => {
        if (session.get()) router.replace('/dashboard');
    }, [router]);

    const submit = async (event: FormEvent<HTMLFormElement>) => {
        event.preventDefault();
        const form = Object.fromEntries(new FormData(event.currentTarget)) as Record<string, string>;
        setBusy(true);
        setError('');
        try {
            if (joining) {
                await api('/users', { email: form.email, password: form.password, full_name: form.full_name || null });
            }
            const { access_token } = await api<{ access_token: string }>(
                '/auth/login',
                new URLSearchParams({ username: form.email, password: form.password }),
            );
            session.set(access_token);
            router.push('/dashboard');
        } catch (reason) {
            setError((reason as Error).message);
            setBusy(false);
        }
    };

    return (
        <main className="alone">
            <form className="panel" onSubmit={submit}>
                <h1>{joining ? 'Create your account' : 'Sign in to AI CFO'}</h1>
                {joining && <Field label="Full name" name="full_name" autoComplete="name" maxLength={255} />}
                <Field label="Email" name="email" type="email" required autoComplete="email" />
                <Field
                    label={joining ? 'Password (at least 8 characters)' : 'Password'}
                    name="password"
                    type="password"
                    required
                    minLength={joining ? 8 : undefined}
                    autoComplete={joining ? 'new-password' : 'current-password'}
                />
                <Problem>{error}</Problem>
                <div className="actions">
                    <button className="primary" disabled={busy}>{joining ? 'Create account' : 'Sign in'}</button>
                    <button type="button" className="link" onClick={() => { setJoining(!joining); setError(''); }}>
                        {joining ? 'I already have an account' : 'Create an account'}
                    </button>
                </div>
            </form>
        </main>
    );
}
