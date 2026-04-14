import React, { useEffect, useState } from 'react';
import { Plus, Book, FileText, Cloud, User, ChevronRight, Settings, Moon, Sun, LogOut } from 'lucide-react';
import axios from 'axios';
import { cn } from '../lib/utils';

const Sidebar = ({ activeTab, setActiveTab, notebookId, setNotebookId, userId, sessionId, theme, toggleTheme, displayName, onLogout }) => {
    const [notebooks, setNotebooks] = useState([]);
    const [loading, setLoading] = useState(false);
    const [uploading, setUploading] = useState(false);
    const fileInputRef = React.useRef(null);

    useEffect(() => {
        fetchNotebooks();
    }, []);

    const fetchNotebooks = async () => {
        setLoading(true);
        try {
            const res = await axios.get('/memory/notebook');
            setNotebooks(res.data);
        } catch (error) {
            console.error("Failed to fetch notebooks", error);
        } finally {
            setLoading(false);
        }
    };

    const createNotebook = async () => {
        const name = prompt("Notebook Title:");
        if (!name) return;
        try {
            const id = Date.now().toString();
            await axios.post(`/memory/notebook?notebook_id=${id}&name=${encodeURIComponent(name)}`);
            fetchNotebooks();
        } catch (error) {
            console.error("Failed to create notebook", error);
        }
    };

    const handleFileUpload = async (event) => {
        const file = event.target.files[0];
        if (!file || !notebookId) return;

        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);
        formData.append('user_id', userId);
        formData.append('notebook_id', notebookId);
        formData.append('session_id', sessionId);

        try {
            await axios.post('/ingest/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            alert("File uploaded successfully!");
            // Optionally refresh sources if we had a list of them
        } catch (error) {
            console.error("Upload failed", error);
            alert("Failed to upload file.");
        } finally {
            setUploading(false);
            if (fileInputRef.current) fileInputRef.current.value = '';
        }
    };

    return (
        <div className="w-80 h-full bg-background border-r border-border flex flex-col p-4 font-sans select-none transition-colors duration-300">
            {/* App Header */}
            <div className="flex items-center gap-3 mb-8 px-2 mt-2">
                <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-lg flex items-center justify-center text-white shadow-sm ring-1 ring-blue-600/10">
                    <span className="font-bold text-sm">N</span>
                </div>
                <span className="font-semibold text-lg text-foreground tracking-tight">NotebookLM</span>
            </div>

            {/* New Notebook Button */}
            <button
                onClick={createNotebook}
                className="flex items-center justify-start gap-3 w-full px-4 py-3 bg-card border border-border rounded-full shadow-sm hover:shadow-md hover:bg-accent/50 transition-all mb-8 text-foreground font-medium group"
            >
                <div className="bg-blue-50 dark:bg-blue-900/30 p-1 rounded-full group-hover:bg-blue-100 dark:group-hover:bg-blue-900/50 transition-colors">
                    <Plus className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                </div>
                <span className="text-sm">New Notebook</span>
            </button>

            {/* Navigation / Sources */}
            <div className="flex-1 overflow-y-auto space-y-8 scrollbar-hide">

                {/* Section: Notebooks */}
                <div>
                    <h3 className="text-[11px] font-bold text-muted-foreground uppercase tracking-wider mb-2 px-2">
                        Your Notebooks
                    </h3>
                    <div className="space-y-0.5">
                        {loading && <div className="px-3 text-sm text-gray-400">Loading...</div>}
                        {notebooks.map((nb) => (
                            <button
                                key={nb.notebook_id}
                                onClick={() => {
                                    setNotebookId(nb.notebook_id);
                                    setActiveTab('chat');
                                }}
                                className={cn(
                                    "w-full flex items-center justify-between px-3 py-2 rounded-lg text-sm text-left transition-all group border border-transparent",
                                    notebookId === nb.notebook_id
                                        ? "bg-blue-50/50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 font-medium border-blue-100/50 dark:border-blue-800/30"
                                        : "text-muted-foreground hover:bg-accent/50 hover:text-foreground"
                                )}
                            >
                                <div className="flex items-center gap-3 overflow-hidden">
                                    <Book className={cn("w-4 h-4 shrink-0 transition-colors", notebookId === nb.notebook_id ? "text-blue-500" : "text-muted-foreground group-hover:text-foreground")} />
                                    <span className="truncate">{nb.name}</span>
                                </div>
                                {notebookId === nb.notebook_id && <div className="w-1.5 h-1.5 rounded-full bg-blue-500" />}
                            </button>
                        ))}
                        {notebooks.length === 0 && !loading && (
                            <div className="text-xs text-gray-400 px-3 italic py-2">No notebooks yet.</div>
                        )}
                    </div>
                </div>

                {/* Section: Resources */}
                <div>
                    <h3 className="text-[11px] font-bold text-muted-foreground uppercase tracking-wider mb-2 px-2">
                        Resources
                    </h3>
                    <div className="space-y-0.5">
                        {/* Drive Button */}
                        <button
                            onClick={() => setActiveTab('drive')}
                            className={cn(
                                "w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm text-left transition-all border border-transparent",
                                activeTab === 'drive' ? "bg-blue-50/50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-300 font-medium border-blue-100/50 dark:border-blue-800/30" : "text-muted-foreground hover:bg-accent/50 hover:text-foreground"
                            )}
                        >
                            <Cloud className={cn("w-4 h-4 shrink-0 transition-colors", activeTab === 'drive' ? "text-blue-500" : "text-muted-foreground")} />
                            <span>Sources & Drive</span>
                        </button>

                        {!notebookId && (
                            <div className="px-3 py-1 text-xs text-muted-foreground italic">
                                Select a notebook to view sources.
                            </div>
                        )}
                    </div>
                </div>
            </div>

            {/* User Profile & Theme Toggle */}
            <div className="mt-4 pt-4 border-t border-border space-y-2">

                {/* Theme Toggle */}
                <button
                    onClick={toggleTheme}
                    className="flex items-center gap-3 px-2 py-2 w-full rounded-lg hover:bg-accent/50 transition-colors text-muted-foreground hover:text-foreground"
                >
                    {theme === 'dark' ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
                    <span className="text-sm font-medium">{theme === 'dark' ? 'Dark Mode' : 'Light Mode'}</span>
                </button>

                <div className="flex items-center gap-3 px-2 py-2 rounded-lg hover:bg-accent/50 cursor-pointer transition-colors group">
                    <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-400 to-purple-400 flex items-center justify-center shadow-sm text-white font-bold text-xs shrink-0">
                        {displayName ? displayName.charAt(0).toUpperCase() : 'U'}
                    </div>
                    <div className="flex flex-col min-w-0">
                        <span className="text-sm font-medium text-foreground truncate">{displayName || 'User'}</span>
                        <span className="text-[10px] text-muted-foreground">Logged in</span>
                    </div>
                    {onLogout && (
                        <button
                            onClick={onLogout}
                            title="Sign out"
                            className="ml-auto p-1.5 rounded-lg text-muted-foreground hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors opacity-0 group-hover:opacity-100"
                        >
                            <LogOut className="w-4 h-4" />
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Sidebar;
