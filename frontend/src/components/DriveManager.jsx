
import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Cloud, Download, File, Folder, Check, AlertCircle, AlertTriangle } from 'lucide-react';
import { cn } from '../lib/utils';

// Google Workspace native types that can't be binary-downloaded
const UNSYNCABLE_MIME_TYPES = new Set([
    'application/vnd.google-apps.document',
    'application/vnd.google-apps.spreadsheet',
    'application/vnd.google-apps.presentation',
    'application/vnd.google-apps.form',
    'application/vnd.google-apps.drawing',
    'application/vnd.google-apps.site',
    'application/vnd.google-apps.script',
    'application/vnd.google-apps.shortcut',
]);

const MIME_LABEL = {
    'application/vnd.google-apps.document': 'Google Doc',
    'application/vnd.google-apps.spreadsheet': 'Google Sheet',
    'application/vnd.google-apps.presentation': 'Google Slides',
    'application/vnd.google-apps.folder': 'Folder',
};

const DriveManager = ({ notebookId, userId = 'user_default' }) => {
    const [isAuthenticated, setIsAuthenticated] = useState(false);
    const [files, setFiles] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [syncStatus, setSyncStatus] = useState({}); // { fileId: 'syncing' | 'done' | 'error' }

    useEffect(() => {
        checkAuthAndFetchFiles();
    }, []);

    const checkAuthAndFetchFiles = async () => {
        setLoading(true);
        setError(null);
        try {
            const res = await axios.get('/drive/files');
            setFiles(res.data.files);
            setIsAuthenticated(true);
        } catch (err) {
            if (err.response && err.response.status === 401) {
                setIsAuthenticated(false);
            } else {
                setError('Failed to fetch files from Drive.');
                console.error(err);
            }
        } finally {
            setLoading(false);
        }
    };

    const handleConnect = async () => {
        try {
            const res = await axios.get('/drive/auth');
            window.location.href = res.data.auth_url;
        } catch (err) {
            setError('Failed to initiate Google Login.');
            console.error(err);
        }
    };

    const handleSync = async (file) => {
        if (!notebookId) {
            alert('Please select or create a notebook first before syncing a file.');
            return;
        }

        setSyncStatus(prev => ({ ...prev, [file.id]: 'syncing' }));
        try {
            await axios.post('/drive/sync', {
                file_id: file.id,
                filename: file.name,
                mime_type: file.mimeType || '',
                user_id: userId,
                notebook_id: notebookId,
            });
            setSyncStatus(prev => ({ ...prev, [file.id]: 'done' }));
        } catch (err) {
            console.error(err);
            const detail = err.response?.data?.detail || `Failed to sync ${file.name}`;
            alert(detail);
            setSyncStatus(prev => ({ ...prev, [file.id]: 'error' }));
        }
    };

    if (loading) {
        return <div className="p-8 text-center text-muted-foreground">Loading Drive...</div>;
    }

    if (!isAuthenticated) {
        return (
            <div className="flex flex-col items-center justify-center h-full p-8 space-y-4">
                <div className="p-4 bg-secondary/20 rounded-full">
                    <Cloud className="w-12 h-12 text-primary" />
                </div>
                <h2 className="text-2xl font-bold">Connect Google Drive</h2>
                <p className="text-muted-foreground text-center max-w-md">
                    Connect your Google Drive to sync documents and files directly into your Personal Agent's knowledge base.
                </p>
                {error && <div className="text-red-500 text-sm flex items-center gap-2"><AlertCircle className="w-4 h-4" /> {error}</div>}
                <button
                    onClick={handleConnect}
                    className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-md font-medium transition-colors flex items-center gap-2"
                >
                    <Cloud className="w-4 h-4" />
                    Connect Drive
                </button>
            </div>
        );
    }

    return (
        <div className="h-full flex flex-col p-6">
            <div className="flex items-center justify-between mb-4">
                <h2 className="text-2xl font-bold flex items-center gap-2">
                    <Cloud className="w-6 h-6 text-blue-500" />
                    Google Drive Files
                </h2>
                <button onClick={checkAuthAndFetchFiles} className="text-sm text-primary hover:underline">
                    Refresh
                </button>
            </div>

            {/* No-notebook warning */}
            {!notebookId && (
                <div className="mb-4 px-4 py-3 rounded-xl bg-yellow-500/10 border border-yellow-500/30 text-yellow-700 dark:text-yellow-400 text-sm flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 shrink-0" />
                    <span>
                        No notebook selected. Go to the <strong>Notebooks</strong> tab to create or pick one before syncing files.
                    </span>
                </div>
            )}

            {error && (
                <div className="mb-4 p-3 bg-red-100/10 text-red-500 rounded-md flex items-center gap-2">
                    <AlertCircle className="w-4 h-4" /> {error}
                </div>
            )}

            <div className="grid gap-3 overflow-auto flex-1">
                {files.length === 0 ? (
                    <div className="text-center text-muted-foreground py-8">No files found.</div>
                ) : (
                    files.map(file => {
                        const isFolder = file.mimeType === 'application/vnd.google-apps.folder';
                        const isUnsyncable = UNSYNCABLE_MIME_TYPES.has(file.mimeType);
                        const status = syncStatus[file.id];
                        const mimeLabel = MIME_LABEL[file.mimeType] || file.mimeType;

                        return (
                            <div
                                key={file.id}
                                className="flex items-center justify-between p-4 bg-background border rounded-lg hover:shadow-sm transition-shadow"
                            >
                                <div className="flex items-center gap-3 min-w-0">
                                    {isFolder ? (
                                        <Folder className="w-8 h-8 text-yellow-500 shrink-0" />
                                    ) : (
                                        <File className="w-8 h-8 text-blue-400 shrink-0" />
                                    )}
                                    <div className="min-w-0">
                                        <div className="font-medium truncate">{file.name}</div>
                                        <div className="text-xs text-muted-foreground">{mimeLabel}</div>
                                    </div>
                                </div>

                                {/* Sync button / status */}
                                {isFolder || isUnsyncable ? (
                                    <span className="text-xs text-muted-foreground italic px-3">
                                        {isFolder ? 'Folder' : 'Export to PDF first'}
                                    </span>
                                ) : status === 'done' ? (
                                    <span className="px-3 py-1.5 rounded-md text-sm font-medium bg-green-500/10 text-green-600 flex items-center gap-1">
                                        <Check className="w-4 h-4" /> Synced
                                    </span>
                                ) : (
                                    <button
                                        onClick={() => handleSync(file)}
                                        disabled={status === 'syncing'}
                                        className={cn(
                                            'px-3 py-1.5 rounded-md text-sm font-medium transition-colors flex items-center gap-2',
                                            status === 'syncing'
                                                ? 'bg-secondary text-secondary-foreground cursor-wait'
                                                : status === 'error'
                                                    ? 'bg-red-500/10 text-red-500 hover:bg-red-500/20'
                                                    : 'bg-primary text-primary-foreground hover:bg-primary/90'
                                        )}
                                    >
                                        {status === 'syncing' ? (
                                            <>
                                                <div className="animate-spin w-3 h-3 border-2 border-current border-t-transparent rounded-full" />
                                                Syncing...
                                            </>
                                        ) : status === 'error' ? (
                                            <><AlertCircle className="w-4 h-4" /> Retry</>
                                        ) : (
                                            <><Download className="w-4 h-4" /> Sync</>
                                        )}
                                    </button>
                                )}
                            </div>
                        );
                    })
                )}
            </div>
        </div>
    );
};

export default DriveManager;
