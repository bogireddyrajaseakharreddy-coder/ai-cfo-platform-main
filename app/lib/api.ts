// The browser only talks to this site. next.config.mjs forwards /api to the API.
export class ApiError extends Error {
    constructor(message: string, public status: number) {
        super(message);
    }
}

export const session = {
    get: () => localStorage.getItem('token'),
    set: (token: string) => localStorage.setItem('token', token),
    clear: () => localStorage.removeItem('token'),
};

function explain(detail: unknown): string {
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail) && detail.length) {
        const { msg = 'Please check the form', loc = [] } = detail[0];
        const field = loc.filter((part: unknown) => typeof part === 'string' && part !== 'body').pop();
        const text = String(msg).replace(/^Value error, /, '');
        return field ? `${String(field).replace(/_/g, ' ')}: ${text}` : text;
    }
    return 'Something went wrong. Please try again.';
}

export async function api<T>(path: string, body?: object | URLSearchParams): Promise<T> {
    const token = session.get();
    const form = body instanceof URLSearchParams;
    let response: Response;
    try {
        response = await fetch(`/api${path}`, {
            method: body ? 'POST' : 'GET',
            headers: {
                ...(token ? { Authorization: `Bearer ${token}` } : {}),
                ...(body && !form ? { 'Content-Type': 'application/json' } : {}),
            },
            body: form ? body : body && JSON.stringify(body),
        });
    } catch {
        throw new ApiError('Cannot reach the server. Check that it is running.', 0);
    }
    const data = await response.json().catch(() => null);
    if (!response.ok) throw new ApiError(explain(data?.detail), response.status);
    return data as T;
}

export const money = (value: string | number) =>
    Number(value).toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

export const day = (value: string) =>
    new Date(`${value}T00:00:00`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });

export const isoDay = (offset = 0) => {
    const date = new Date();
    date.setDate(date.getDate() + offset);
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
};

export const words = (value: string) => {
    const text = value.replace(/_/g, ' ');
    return text === 'upi' ? 'UPI' : text.charAt(0).toUpperCase() + text.slice(1);
};
