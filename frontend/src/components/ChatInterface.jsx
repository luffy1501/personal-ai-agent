import React, { useState, useEffect, useRef } from 'react';
import { Send, Paperclip, Bot, User, Sparkles, HelpCircle } from 'lucide-react';
import axios from 'axios';
import { cn } from '../lib/utils';
import AudioOverview from './AudioOverview';

const ChatInterface = ({ sessionId, notebookId, userId }) => {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const scrollRef = useRef(null);

    // Mock Suggested Questions (In a real app, these would come from the backend based on context)
    const suggestedQuestions = [
        "Summarize the key themes",
        "What are the main arguments?",
        "Create a timeline of events"
    ];

    useEffect(() => {
        if (sessionId) fetchHistory();
    }, [sessionId]);

    useEffect(() => {
        scrollToBottom();
    }, [messages, loading]);

    const scrollToBottom = () => {
        scrollRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    const fetchHistory = async () => {
        if (!sessionId) return;
        try {
            const res = await axios.get(`/memory/thread/${sessionId}`);
            setMessages(res.data);
        } catch (error) {
            console.error("Failed to fetch history", error);
        }
    };

    const fileInputRef = useRef(null);

    const handleFileUpload = async (event) => {
        const file = event.target.files[0];
        if (!file || !notebookId) {
            if (!notebookId) alert("Please select a notebook first.");
            return;
        }

        const formData = new FormData();
        formData.append('file', file);
        formData.append('user_id', userId);
        formData.append('notebook_id', notebookId);
        formData.append('session_id', sessionId);

        const uploadMsg = { role: 'assistant', content: `Uploading ${file.name}...` };
        setMessages(prev => [...prev, uploadMsg]);

        try {
            const res = await axios.post('/ingest/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            if (res.data.status === 'uploaded_but_failed_ingestion') {
                setMessages(prev => [...prev, { role: 'assistant', content: `⚠️ **${file.name}** was saved but indexing failed. Check backend logs for details. RAG may not work for this file.` }]);
            } else {
                setMessages(prev => [...prev, { role: 'assistant', content: `✅ Successfully uploaded **${file.name}**. You can now ask questions about it.` }]);
            }
        } catch (error) {
            console.error("Upload failed", error);
            const detail = error.response?.data?.detail || error.message;
            setMessages(prev => [...prev, { role: 'assistant', content: `❌ Failed to upload ${file.name}: ${detail}` }]);
        } finally {
            if (fileInputRef.current) fileInputRef.current.value = '';
        }
    };

    const handleSend = async (text = input) => {
        if (!text.trim()) return;

        if (!notebookId) {
            alert("Please create or select a notebook before sending a query. Go to the Notebooks tab to create one.");
            return;
        }

        const userMsg = { role: 'user', content: text };
        setMessages(prev => [...prev, userMsg]);
        setInput('');
        setLoading(true);

        try {
            const payload = {
                user_id: userId,
                session_id: sessionId,
                notebook_id: notebookId || "",
                query: text
            };

            const res = await axios.post('/query/', payload);

            let answerText = "";
            if (typeof res.data.result === 'object') {
                // Handle Swarm/Aggregator response format (object)
                answerText = res.data.result.answer || JSON.stringify(res.data.result);
            } else {
                // Backend sometimes returns a JSON string — try to parse it first
                try {
                    const parsed = JSON.parse(res.data.result);
                    answerText = parsed.answer || JSON.stringify(parsed);
                } catch {
                    answerText = String(res.data.result);
                }
            }

            const assistantMsg = {
                role: 'assistant',
                content: answerText
            };

            setMessages(prev => [...prev, assistantMsg]);
        } catch (error) {
            console.error("Query failed", error);
            setMessages(prev => [...prev, { role: 'assistant', content: "Error: Failed to process query." }]);
        } finally {
            setLoading(false);
        }
    };

    // Helper to render citations (e.g., [1], [2]) as cleaner chips
    const renderMessageContent = (content) => {
        // Regex to find [n] patterns
        const parts = content.split(/(\[\d+\])/g);
        return parts.map((part, i) => {
            if (part.match(/^\[\d+\]$/)) {
                return (
                    <span key={i} className="inline-flex items-center justify-center w-5 h-5 ml-1 text-[10px] font-bold text-blue-600 bg-blue-50 rounded-full cursor-pointer hover:bg-blue-100 align-super">
                        {part.replace(/[\[\]]/g, '')}
                    </span>
                );
            }
            return part;
        });
    };

    return (
        <div className="flex flex-col h-full bg-background relative font-sans transition-colors duration-300">
            {/* Main Scrollable Area */}
            <div className="flex-1 overflow-y-auto">
                <div className="max-w-3xl mx-auto px-6 py-8">

                    {/* No-notebook warning banner */}
                    {!notebookId && (
                        <div className="mb-4 px-4 py-3 rounded-xl bg-yellow-500/10 border border-yellow-500/30 text-yellow-700 dark:text-yellow-400 text-sm flex items-center gap-2">
                            <span>⚠️</span>
                            <span>No notebook selected. Go to <strong>Notebooks</strong> tab to create or pick one before uploading files or asking questions.</span>
                        </div>
                    )}

                    {/* Audio Overview at the top if inside a notebook */}
                    {notebookId && (
                        <div className="mb-8 animate-in slide-in-from-top-4 duration-500">
                            <AudioOverview
                                notebookId={notebookId}
                                // For demo purposes, we pass a hardcoded summary or the last message
                                summaryText={messages.findLast(m => m.role === 'assistant')?.content || "Welcome to your notebook. I can read key insights and summaries to you."}
                            />
                        </div>
                    )}

                    {/* Chat Messages */}
                    <div className="space-y-8 pb-32">
                        {messages.length === 0 && (
                            <div className="text-center py-20 opacity-50">
                                <div className="w-16 h-16 bg-blue-50 dark:bg-blue-900/20 rounded-full flex items-center justify-center mx-auto mb-4">
                                    <Sparkles className="w-8 h-8 text-blue-400" />
                                </div>
                                <h3 className="text-xl font-medium text-foreground mb-2">Ready to help</h3>
                                <p className="text-sm text-muted-foreground max-w-xs mx-auto">Upload documents to the source panel or ask questions to get started.</p>
                            </div>
                        )}

                        {messages.map((msg, idx) => (
                            <div key={idx} className={cn("group flex gap-4 animate-in fade-in slide-in-from-bottom-2 duration-300", msg.role === 'user' ? "flex-row-reverse" : "")}>
                                {/* Avatar */}
                                <div className={cn(
                                    "w-8 h-8 rounded-full flex items-center justify-center shrink-0 border shadow-sm",
                                    msg.role === 'user' ? "bg-muted text-muted-foreground border-border" : "bg-gradient-to-br from-blue-500 to-indigo-600 text-white border-transparent"
                                )}>
                                    {msg.role === 'user' ? <User className="w-4 h-4" /> : <Sparkles className="w-4 h-4" />}
                                </div>

                                {/* Content Bubble */}
                                <div className={cn(
                                    "max-w-[85%] text-sm leading-relaxed",
                                    msg.role === 'user'
                                        ? "bg-secondary px-4 py-3 rounded-2xl rounded-tr-sm text-foreground"
                                        : "px-2 py-1 text-foreground w-full"
                                )}>
                                    {msg.role === 'assistant' ? (
                                        <div className="markdown-prose dark:prose-invert">
                                            {renderMessageContent(msg.content)}
                                        </div>
                                    ) : (
                                        msg.content
                                    )}
                                </div>
                            </div>
                        ))}

                        {loading && (
                            <div className="flex gap-4">
                                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shrink-0 animate-pulse">
                                    <Sparkles className="w-4 h-4 text-white" />
                                </div>
                                <div className="space-y-2 w-full pt-2">
                                    <div className="h-2 w-24 bg-secondary rounded animate-pulse" />
                                    <div className="h-2 w-full max-w-sm bg-muted rounded animate-pulse" />
                                </div>
                            </div>
                        )}
                        <div ref={scrollRef} />
                    </div>
                </div>
            </div>

            {/* Floating Input Area */}
            <div className="absolute bottom-0 left-0 right-0 p-6 bg-gradient-to-t from-background via-background/80 to-transparent z-20">
                <div className="max-w-3xl mx-auto space-y-4">

                    {/* Suggested Questions */}
                    {messages.length > 0 && !loading && (
                        <div className="flex gap-2 overflow-x-auto pb-2 scrollbar-hide">
                            {suggestedQuestions.map((q, i) => (
                                <button
                                    key={i}
                                    onClick={() => handleSend(q)}
                                    className="whitespace-nowrap px-4 py-2 bg-card border border-border rounded-full text-xs font-medium text-muted-foreground hover:bg-accent/50 hover:border-blue-300 transition-colors shadow-sm flex items-center gap-2"
                                >
                                    <HelpCircle className="w-3 h-3 text-blue-400" />
                                    {q}
                                </button>
                            ))}
                        </div>
                    )}

                    {/* Input Box */}
                    <div className="relative group">
                        <div className="relative bg-card border border-border rounded-[28px] shadow-lg hover:shadow-xl transition-shadow flex items-end p-2 pl-4 focus-within:ring-2 focus-within:ring-blue-100 dark:focus-within:ring-blue-900/30">
                            <textarea
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                onKeyDown={(e) => {
                                    if (e.key === 'Enter' && !e.shiftKey) {
                                        e.preventDefault();
                                        handleSend();
                                    }
                                }}
                                placeholder="Ask about your documents..."
                                className="flex-1 bg-transparent border-none resize-none focus:outline-none max-h-32 py-3 text-base text-foreground placeholder:text-muted-foreground"
                                rows={1}
                                style={{ minHeight: '48px' }}
                            />

                            <div className="flex items-center gap-2 pb-1.5 pr-2">
                                <input
                                    type="file"
                                    ref={fileInputRef}
                                    onChange={handleFileUpload}
                                    className="hidden"
                                    accept=".pdf,.txt,.docx"
                                />
                                <button
                                    onClick={() => fileInputRef.current?.click()}
                                    className="p-2 text-muted-foreground hover:text-foreground hover:bg-accent/50 rounded-full transition-colors"
                                    title="Upload document"
                                >
                                    <Paperclip className="w-5 h-5" />
                                </button>
                                <button
                                    onClick={() => handleSend()}
                                    disabled={!input.trim() || loading}
                                    className="p-2.5 bg-blue-600 text-white rounded-full hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-md active:scale-95"
                                >
                                    <Send className="w-5 h-5" />
                                </button>
                            </div>
                        </div>
                    </div>

                    <div className="text-center">
                        <p className="text-[10px] text-gray-400">
                            NotebookLM may display inaccurate info, so double-check its responses.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default ChatInterface;
