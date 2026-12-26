'use client';

import { ReactNode, useId } from 'react';

import { words } from './api';

export function Page({ title, action, children }: { title: string; action?: ReactNode; children: ReactNode }) {
    return (
        <>
            <div className="page-head">
                <h1>{title}</h1>
                {action}
            </div>
            {children}
        </>
    );
}

export function Field({ label, children, ...input }: { label: string; children?: ReactNode } & Record<string, any>) {
    const id = useId();
    return (
        <div className="field">
            <label htmlFor={id}>{label}</label>
            {children ? <select id={id} {...input}>{children}</select> : <input id={id} {...input} />}
        </div>
    );
}

export function Problem({ children }: { children: ReactNode }) {
    return children ? <p className="problem" role="alert">{children}</p> : null;
}

const ATTENTION: Record<string, string> = { overdue: 'bad', partially_paid: 'warn' };

export function Status({ value }: { value: string }) {
    return <span className={ATTENTION[value]}>{words(value)}</span>;
}

type Column<T> = { name: string; number?: boolean; show: (row: T) => ReactNode };

export function Table<T extends { id: number }>({
    rows, columns, empty, error,
}: { rows: T[] | undefined; columns: Column<T>[]; empty: string; error?: string }) {
    if (error) return <Problem>{error}</Problem>;
    if (!rows) return <p className="muted">Loading</p>;
    if (!rows.length) return <p className="empty">{empty}</p>;
    return (
        <div className="table-wrap" tabIndex={0}>
            <table>
                <thead>
                    <tr>{columns.map((c) => <th key={c.name} className={c.number ? 'num' : ''}>{c.name}</th>)}</tr>
                </thead>
                <tbody>
                    {rows.map((row) => (
                        <tr key={row.id}>
                            {columns.map((c) => <td key={c.name} className={c.number ? 'num' : ''}>{c.show(row)}</td>)}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}
