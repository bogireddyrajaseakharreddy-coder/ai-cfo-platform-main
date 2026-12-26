'use client';

import { FormEvent, useState } from 'react';

import { api, words } from '../../lib/api';
import { Field, Page, Problem } from '../../lib/ui';
import { useAction, useWorkspace } from '../../lib/workspace';

type Reply = { question: string; answer: string; source: string };

export default function AssistantPage() {
    const { organization } = useWorkspace();
    const [replies, setReplies] = useState<Reply[]>([]);
    const [question, setQuestion] = useState('');
    const ask = useAction();

    const submit = async (event: FormEvent) => {
        event.preventDefault();
        await ask.run(async () => {
            const reply = await api<Reply>('/assistant', { organization_id: organization.id, question });
            setReplies((all) => [{ ...reply, question }, ...all]);
            setQuestion('');
        });
    };

    return (
        <Page title="Assistant">
            <p className="muted">Ask about your sales, cash, unpaid invoices or account balances. It can read your records but cannot change them.</p>
            <form className="panel" onSubmit={submit}>
                <Field label="Your question" required maxLength={1000} value={question} onChange={(e: any) => setQuestion(e.target.value)} />
                <Problem>{ask.error}</Problem>
                <div className="actions">
                    <button className="primary" disabled={ask.busy}>{ask.busy ? 'Asking' : 'Ask'}</button>
                </div>
            </form>
            {replies.map((reply, i) => (
                <article className="panel" key={replies.length - i}>
                    <h2>{reply.question}</h2>
                    <p className="answer">{reply.answer}</p>
                    <p className="muted">Written by AI from: {words(reply.source).toLowerCase()}. Check it before you rely on it.</p>
                </article>
            ))}
        </Page>
    );
}
