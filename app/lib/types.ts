export type Organization = { id: number; name: string };
export type User = { id: number; email: string; full_name: string | null };
export type Contact = {
    id: number;
    name: string;
    email: string | null;
    phone: string | null;
    address: string | null;
    gst_number?: string | null;
};
export type Account = { id: number; code: string; name: string; type: string; balance: string };
export type Invoice = {
    id: number;
    customer_id: number;
    invoice_number: string;
    invoice_date: string;
    due_date: string;
    status: string;
    total: string;
    paid: string;
    outstanding: string;
};
export type Payment = {
    id: number;
    invoice_id: number | null;
    payment_number: string;
    payment_date: string;
    amount: string;
    payment_method: string;
    status: string;
};
export type JournalEntry = {
    id: number;
    entry_date: string;
    description: string;
    reference: string | null;
    source: string;
    lines: { id: number; account_id: number; debit: string; credit: string }[];
};
export type Summary = Record<
    'customers' | 'vendors' | 'invoices' | 'payments' | 'sales' | 'payments_received' | 'outstanding' | 'overdue' | 'cash_and_bank',
    string | number
>;
