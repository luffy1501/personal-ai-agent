import React, { useState, useEffect } from 'react';
import { Play, Square, Headphones, Volume2, Globe } from 'lucide-react';
import { cn } from '../lib/utils';

const AudioOverview = ({ notebookId, summaryText }) => {
    const [isPlaying, setIsPlaying] = useState(false);
    const [isGenerating, setIsGenerating] = useState(false);

    // Simulate audio generation / loading state
    const handleGenerate = () => {
        setIsGenerating(true);
        // Simulate a delay for "generating" the audio (2 seconds)
        setTimeout(() => {
            setIsGenerating(false);
            handlePlay();
        }, 2000);
    };

    const handlePlay = () => {
        if (!summaryText) return;

        // Native Browser TTS
        const utterance = new SpeechSynthesisUtterance(summaryText);
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        utterance.volume = 1.0;

        // Try to find a good voice
        const voices = window.speechSynthesis.getVoices();
        // Prefer a female Google/Microsoft voice if available for clarity
        const preferredVoice = voices.find(v => v.name.includes("Google") || v.name.includes("Zira")) || voices[0];
        if (preferredVoice) utterance.voice = preferredVoice;

        utterance.onend = () => setIsPlaying(false);

        window.speechSynthesis.cancel(); // Stop any previous
        window.speechSynthesis.speak(utterance);
        setIsPlaying(true);
    };

    const handleStop = () => {
        window.speechSynthesis.cancel();
        setIsPlaying(false);
    };

    useEffect(() => {
        // Cleanup on unmount
        return () => window.speechSynthesis.cancel();
    }, []);

    if (!notebookId) return null;

    return (
        <div className="mb-6">
            <div className="bg-card border border-border rounded-xl p-4 shadow-sm flex items-center justify-between">
                <div className="flex items-center gap-4">
                    <div className="w-10 h-10 rounded-full bg-blue-50 dark:bg-blue-900/20 flex items-center justify-center text-blue-600 dark:text-blue-400">
                        <Headphones className="w-5 h-5" />
                    </div>
                    <div>
                        <h3 className="font-semibold text-foreground">Audio Overview</h3>
                        <p className="text-sm text-muted-foreground">Listen to a deep dive of your sources.</p>
                    </div>
                </div>

                <div className="flex items-center gap-3">
                    {isPlaying ? (
                        <div className="flex items-center gap-3">
                            <div className="flex items-center gap-1 h-4">
                                {/* Fake Waveform Animation */}
                                {[...Array(5)].map((_, i) => (
                                    <div key={i} className="w-1 bg-blue-500 rounded-full animate-pulse" style={{ height: `${Math.random() * 100}%`, animationDuration: '0.4s' }} />
                                ))}
                            </div>
                            <button
                                onClick={handleStop}
                                className="px-4 py-2 bg-card border border-border text-foreground rounded-full text-sm font-medium hover:bg-accent/50 transition-colors flex items-center gap-2"
                            >
                                <Square className="w-4 h-4 fill-current" />
                                Stop
                            </button>
                        </div>
                    ) : (
                        <button
                            onClick={handleGenerate}
                            disabled={isGenerating || !summaryText}
                            className={cn(
                                "px-4 py-2 bg-primary text-primary-foreground rounded-full text-sm font-medium hover:bg-primary/90 transition-colors flex items-center gap-2 shadow-sm",
                                (isGenerating || !summaryText) && "opacity-50 cursor-not-allowed"
                            )}
                        >
                            {isGenerating ? (
                                <>
                                    <Globe className="w-4 h-4 animate-spin" />
                                    Generating...
                                </>
                            ) : (
                                <>
                                    <Play className="w-4 h-4 fill-current" />
                                    Play
                                </>
                            )}
                        </button>
                    )}
                </div>
            </div>
        </div>
    );
};

export default AudioOverview;
