import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Book, FileText, Calendar } from 'lucide-react';

const NotebookManager = ({ setNotebookId, setActiveTab }) => {
    const [notebooks, setNotebooks] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchNotebooks();
    }, []);

    const fetchNotebooks = async () => {
        try {
            const res = await axios.get('/memory/notebook');
            setNotebooks(res.data);
        } catch (error) {
            console.error("Failed to fetch notebooks", error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="p-8 h-full overflow-auto">
            <h1 className="text-3xl font-bold mb-2">Notebooks</h1>
            <p className="text-muted-foreground mb-8">Manage your research projects and contexts.</p>

            {loading ? (
                <div>Loading...</div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {notebooks.map((nb) => (
                        <div
                            key={nb.notebook_id}
                            onClick={() => {
                                setNotebookId(nb.notebook_id);
                                setActiveTab('chat');
                            }}
                            className="group border rounded-xl p-6 hover:border-primary/50 hover:shadow-md transition-all cursor-pointer bg-card/50"
                        >
                            <div className="flex items-start justify-between mb-4">
                                <div className="p-3 bg-primary/10 text-primary rounded-lg group-hover:bg-primary group-hover:text-primary-foreground transition-colors">
                                    <Book className="w-6 h-6" />
                                </div>
                            </div>
                            <h3 className="font-semibold text-lg mb-1">{nb.name}</h3>
                            <p className="text-sm text-muted-foreground line-clamp-2">
                                {nb.description || "No description provided."}
                            </p>

                            <div className="mt-4 pt-4 border-t flex items-center gap-4 text-xs text-muted-foreground">
                                <div className="flex items-center gap-1">
                                    <FileText className="w-3 h-3" />
                                    <span>{nb.file_count || 0} Files</span>
                                </div>
                                <div className="flex items-center gap-1">
                                    <Calendar className="w-3 h-3" />
                                    <span>Created Recently</span>
                                </div>
                            </div>
                        </div>
                    ))}

                    {/* Add New Card */}
                    <button
                        onClick={() => {
                            const name = prompt("Enter notebook name:");
                            if (name) {
                                const id = Date.now().toString();
                                axios.post(`/memory/notebook?notebook_id=${id}&name=${encodeURIComponent(name)}`)
                                    .then(() => fetchNotebooks());
                            }
                        }}
                        className="border border-dashed rounded-xl p-6 flex flex-col items-center justify-center text-muted-foreground hover:text-primary hover:border-primary/50 hover:bg-muted/20 transition-all gap-2"
                    >
                        <div className="w-12 h-12 rounded-full bg-muted flex items-center justify-center">
                            <span className="text-2xl">+</span>
                        </div>
                        <span className="font-medium">Create New Notebook</span>
                    </button>
                </div>
            )}
        </div>
    );
};

export default NotebookManager;
