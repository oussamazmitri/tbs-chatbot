import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Bot, User as UserIcon, LogOut, Loader2 } from 'lucide-react';
import axios from 'axios';

export default function ChatInterface() {
    const [messages, setMessages] = useState([]);
    const [input, setInput] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const messagesEndRef = useRef(null);
    const navigate = useNavigate();
    const userid = localStorage.getItem('userid');

    useEffect(() => {
        if (!userid) {
            navigate('/');
        }
        setMessages([{ id: 0, text: "Hello! I'm your AI assistant. How can I help you today?", isBot: true }]);
    }, [userid, navigate]);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isLoading]);

    const handleLogout = () => {
        localStorage.removeItem('userid');
        navigate('/');
    };

    const handleSend = async (e) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMessage = input.trim();
        setInput('');
        setMessages(prev => [...prev, { id: Date.now(), text: userMessage, isBot: false }]);
        setIsLoading(true);

        try {
            const res = await axios.post('/enter_prompt', {
                prompt: userMessage,
                userid: parseInt(userid)
            });

            setMessages(prev => [...prev, {
                id: Date.now() + 1,
                text: res.data.response || "No response received.",
                isBot: true
            }]);
        } catch (err) {
            const errorMsg = err.response?.data?.error || 'Failed to get response. Make sure you are logged in.';
            setMessages(prev => [...prev, {
                id: Date.now() + 1,
                text: `Error: ${errorMsg}`,
                isBot: true,
                isError: true
            }]);
            if (err.response?.status === 401 || err.response?.data?.error?.includes('log in')) {
                setTimeout(() => {
                    handleLogout();
                }, 3000);
            }
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', padding: '1.5rem', maxWidth: '900px', margin: '0 auto', width: '100%' }}>
            {/* Header */}
            <motion.div
                className="glass-panel"
                initial={{ y: -20, opacity: 0 }}
                animate={{ y: 0, opacity: 1 }}
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem 1.5rem', marginBottom: '1.5rem' }}
            >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                    <div style={{ width: '40px', height: '40px', borderRadius: '50%', background: 'var(--accent-color)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 4px 12px rgba(59, 130, 246, 0.4)' }}>
                        <Bot size={24} color="white" />
                    </div>
                    <div>
                        <h1 style={{ fontSize: '1.2rem', margin: 0, fontWeight: 600 }}>TBS AI Agent</h1>
                        <span style={{ fontSize: '0.8rem', color: 'var(--success-color)', display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                            <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--success-color)', boxShadow: '0 0 8px var(--success-color)' }}></span>
                            Online
                        </span>
                    </div>
                </div>
                <button onClick={handleLogout} style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', background: 'transparent', border: '1px solid var(--surface-border)', color: 'var(--text-secondary)' }}>
                    <LogOut size={18} />
                    <span style={{ display: 'none', '@media (min-width: 600px)': { display: 'inline' } }}>Logout</span>
                </button>
            </motion.div>

            {/* Chat Area */}
            <motion.div
                className="glass-panel"
                initial={{ opacity: 0, scale: 0.98 }}
                animate={{ opacity: 1, scale: 1 }}
                style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}
            >
                <div style={{ flex: 1, overflowY: 'auto', padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem', scrollBehavior: 'smooth' }}>
                    <AnimatePresence>
                        {messages.map((msg) => (
                            <motion.div
                                key={msg.id}
                                initial={{ opacity: 0, y: 10, scale: 0.95 }}
                                animate={{ opacity: 1, y: 0, scale: 1 }}
                                style={{
                                    display: 'flex',
                                    flexDirection: msg.isBot ? 'row' : 'row-reverse',
                                    gap: '1rem',
                                    alignItems: 'flex-start'
                                }}
                            >
                                <div style={{
                                    width: '36px', height: '36px', borderRadius: '50%', flexShrink: 0,
                                    background: msg.isBot ? 'var(--surface-bg)' : 'var(--accent-color)',
                                    border: '1px solid var(--surface-border)',
                                    display: 'flex', alignItems: 'center', justifyContent: 'center'
                                }}>
                                    {msg.isBot ? <Bot size={20} color="var(--accent-color)" /> : <UserIcon size={20} color="white" />}
                                </div>
                                <div style={{
                                    maxWidth: '75%',
                                    background: msg.isError ? 'rgba(239, 68, 68, 0.1)' : (msg.isBot ? 'var(--surface-bg)' : 'var(--accent-color)'),
                                    border: msg.isError ? '1px solid rgba(239, 68, 68, 0.3)' : (msg.isBot ? '1px solid var(--surface-border)' : 'none'),
                                    color: msg.isError ? 'var(--error-color)' : (msg.isBot ? 'var(--text-primary)' : 'white'),
                                    padding: '1rem 1.25rem',
                                    borderRadius: '20px',
                                    borderTopLeftRadius: msg.isBot ? '4px' : '20px',
                                    borderTopRightRadius: msg.isBot ? '20px' : '4px',
                                    boxShadow: '0 4px 12px rgba(0,0,0,0.05)',
                                    lineHeight: 1.6
                                }}>
                                    {msg.text}
                                </div>
                            </motion.div>
                        ))}
                        {isLoading && (
                            <motion.div
                                initial={{ opacity: 0, y: 10 }}
                                animate={{ opacity: 1, y: 0 }}
                                style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}
                            >
                                <div style={{ width: '36px', height: '36px', borderRadius: '50%', background: 'var(--surface-bg)', border: '1px solid var(--surface-border)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                                    <Bot size={20} color="var(--accent-color)" />
                                </div>
                                <div style={{ padding: '1rem', background: 'var(--surface-bg)', borderRadius: '20px', borderTopLeftRadius: '4px', border: '1px solid var(--surface-border)' }}>
                                    <Loader2 className="spinner" size={20} style={{ animation: 'spin 1s linear infinite', color: 'var(--accent-color)' }} />
                                </div>
                            </motion.div>
                        )}
                    </AnimatePresence>
                    <div ref={messagesEndRef} />
                </div>

                {/* Input Area */}
                <div style={{ padding: '1.25rem', borderTop: '1px solid var(--surface-border)', background: 'rgba(15, 23, 42, 0.4)' }}>
                    <form onSubmit={handleSend} style={{ display: 'flex', gap: '0.75rem', position: 'relative' }}>
                        <input
                            type="text"
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            placeholder="Ask me anything..."
                            className="input-field"
                            style={{ paddingRight: '4rem', borderRadius: '24px', background: 'var(--bg-color)', border: '1px solid var(--surface-border)' }}
                            disabled={isLoading}
                        />
                        <button
                            type="submit"
                            disabled={isLoading || !input.trim()}
                            style={{
                                position: 'absolute', right: '0.4rem', top: '50%', transform: 'translateY(-50%)',
                                background: input.trim() ? 'var(--accent-color)' : 'transparent',
                                color: input.trim() ? 'white' : 'var(--text-secondary)',
                                border: 'none', width: '38px', height: '38px', borderRadius: '50%',
                                display: 'flex', alignItems: 'center', justifyContent: 'center',
                                padding: 0, cursor: input.trim() ? 'pointer' : 'default',
                                backdropFilter: 'none', transition: 'all 0.2s',
                                boxShadow: input.trim() ? '0 4px 12px rgba(59, 130, 246, 0.4)' : 'none'
                            }}
                        >
                            <Send size={18} style={{ marginLeft: '2px' }} />
                        </button>
                    </form>
                </div>
            </motion.div>
            <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        ::-webkit-scrollbar {
          width: 8px;
        }
        ::-webkit-scrollbar-track {
          background: transparent;
        }
        ::-webkit-scrollbar-thumb {
          background: var(--surface-border);
          border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
          background: rgba(255, 255, 255, 0.2);
        }
      `}</style>
        </div>
    );
}
