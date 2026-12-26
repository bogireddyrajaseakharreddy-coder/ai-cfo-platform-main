'use client';

import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';

import { ApiError, api, session } from './api';
import type { Organization, User } from './types';

type Workspace = { user: User; organization: Organization };

export const WorkspaceContext = createContext<Workspace | null>(null);

export function useWorkspace() {
    const workspace = useContext(WorkspaceContext);
    if (!workspace) throw new Error('useWorkspace needs the workspace layout');
    return workspace;
}

export function signOut() {
    session.clear();
    window.location.href = '/';
}

/** Loads one or more lists for the current organisation. */
export function useRecords<T>(paths: string[]) {
    const { organization } = useWorkspace();
    const [data, setData] = useState<T | null>(null);
    const [error, setError] = useState('');
    const key = paths.join(' ');
    const latest = useRef(0);

    const reload = useCallback(async () => {
        const run = ++latest.current;
        try {
            const all = await Promise.all(key.split(' ').map((path) => api(`${path}?organization_id=${organization.id}`)));
            if (run === latest.current) {
                setData(all as T);
                setError('');
            }
        } catch (reason) {
            if (reason instanceof ApiError && reason.status === 401) signOut();
            else if (run === latest.current) setError((reason as Error).message);
        }
    }, [key, organization.id]);

    useEffect(() => {
        setData(null);
        reload();
    }, [reload]);

    return { data, error, reload };
}

/** Runs a save, shows its error, and stops a second click while it is running. */
export function useAction() {
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState('');
    const running = useRef(false);

    const run = async (work: () => Promise<unknown>) => {
        if (running.current) return false;
        running.current = true;
        setBusy(true);
        setError('');
        try {
            await work();
            return true;
        } catch (reason) {
            if (reason instanceof ApiError && reason.status === 401) signOut();
            setError((reason as Error).message);
            return false;
        } finally {
            running.current = false;
            setBusy(false);
        }
    };
    return { busy, error, run };
}
