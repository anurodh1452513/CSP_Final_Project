import React, { useState, useEffect, useRef, useContext } from 'react';
import { ThemeContext } from '../context/ThemeContext';
import {
  Chat as ChatIcon,
  Send,
  Close,
  Minimize,
  AttachFile,
  EmojiEmotions,
  MoreVert
} from '@mui/icons-material';
import '../styles/components/chatWidget.css';

const ChatWidget = () => {
  const { darkMode } = useContext(ThemeContext);
  const [isOpen, setIsOpen] = useState(false);
  const [isMinimized, setIsMinimized] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [onlineUsers] = useState([
    { id: 1, name: 'Forensic Analyst', status: 'online', avatar: '🔬' },
    { id: 2, name: 'AI Specialist', status: 'online', avatar: '🤖' },
    { id: 3, name: 'OSINT Expert', status: 'away', avatar: '🕵️' }
  ]);
  const [unreadCount, setUnreadCount] = useState(0);
  const messagesEndRef = useRef(null);
  const chatContainerRef = useRef(null);

  // Load messages from localStorage on mount
  useEffect(() => {
    const savedMessages = localStorage.getItem('dcats_chat_messages');
    if (savedMessages) {
      try {
        setMessages(JSON.parse(savedMessages));
      } catch (e) {
        console.error('Failed to load chat messages:', e);
      }
    }

    // Simulate initial system message
    if (!savedMessages) {
      const welcomeMessage = {
        id: Date.now(),
        sender: 'System',
        text: 'Welcome to DCATS Team Chat! Collaborate with your forensic team in real-time.',
        timestamp: new Date().toISOString(),
        type: 'system'
      };
      setMessages([welcomeMessage]);
      localStorage.setItem('dcats_chat_messages', JSON.stringify([welcomeMessage]));
    }
  }, []);

  // Save messages to localStorage whenever they change
  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem('dcats_chat_messages', JSON.stringify(messages));
    }
  }, [messages]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Simulate receiving messages (in production, this would be WebSocket/Socket.io)
  useEffect(() => {
    const interval = setInterval(() => {
      // Only simulate messages occasionally to avoid spam
      if (Math.random() < 0.1 && !isOpen) {
        const simulatedMessage = {
          id: Date.now(),
          sender: onlineUsers[Math.floor(Math.random() * onlineUsers.length)].name,
          text: [
            'New scan completed - check Dashboard',
            'AI detection confidence: 87%',
            'OSINT analysis ready for review',
            'Metadata anomaly detected in latest upload',
            'Review requested for case #' + Math.floor(Math.random() * 1000)
          ][Math.floor(Math.random() * 5)],
          timestamp: new Date().toISOString(),
          type: 'received'
        };
        setMessages(prev => [...prev, simulatedMessage]);
        setUnreadCount(prev => prev + 1);
      }
    }, 30000); // Check every 30 seconds

    return () => clearInterval(interval);
  }, [isOpen, onlineUsers]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSendMessage = (e) => {
    e.preventDefault();
    if (inputText.trim()) {
      const newMessage = {
        id: Date.now(),
        sender: 'You',
        text: inputText.trim(),
        timestamp: new Date().toISOString(),
        type: 'sent'
      };
      setMessages(prev => [...prev, newMessage]);
      setInputText('');

      // Simulate AI response after 2 seconds
      setTimeout(() => {
        const aiResponse = {
          id: Date.now() + 1,
          sender: 'AI Specialist',
          text: 'Message received. Processing your request...',
          timestamp: new Date().toISOString(),
          type: 'received'
        };
        setMessages(prev => [...prev, aiResponse]);
      }, 2000);
    }
  };

  const toggleChat = () => {
    setIsOpen(!isOpen);
    if (!isOpen) {
      setIsMinimized(false);
      setUnreadCount(0); // Clear unread count when opening
    }
  };

  const toggleMinimize = () => {
    setIsMinimized(!isMinimized);
  };

  const formatTime = (timestamp) => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
  };

  const clearChat = () => {
    if (window.confirm('Are you sure you want to clear all messages?')) {
      setMessages([]);
      localStorage.removeItem('dcats_chat_messages');
    }
  };

  return (
    <>
      {/* Chat Toggle Button */}
      {!isOpen && (
        <button
          className={`chat-toggle-btn ${darkMode ? 'dark' : ''}`}
          onClick={toggleChat}
          aria-label="Open Chat"
        >
          <ChatIcon sx={{ fontSize: 28 }} />
          {unreadCount > 0 && (
            <span className="unread-badge">{unreadCount > 9 ? '9+' : unreadCount}</span>
          )}
        </button>
      )}

      {/* Chat Window */}
      {isOpen && (
        <div className={`chat-widget ${darkMode ? 'dark' : ''} ${isMinimized ? 'minimized' : ''}`}>
          {/* Chat Header */}
          <div className="chat-header">
            <div className="chat-header-left">
              <ChatIcon sx={{ fontSize: 20 }} />
              <span className="chat-title">Team Chat</span>
              <span className="online-indicator">
                <span className="pulse-dot"></span>
                {onlineUsers.filter(u => u.status === 'online').length} online
              </span>
            </div>
            <div className="chat-header-actions">
              <button onClick={toggleMinimize} className="icon-btn" aria-label="Minimize">
                <Minimize sx={{ fontSize: 18 }} />
              </button>
              <button onClick={clearChat} className="icon-btn" aria-label="Clear Chat">
                <MoreVert sx={{ fontSize: 18 }} />
              </button>
              <button onClick={toggleChat} className="icon-btn" aria-label="Close Chat">
                <Close sx={{ fontSize: 18 }} />
              </button>
            </div>
          </div>

          {/* Online Users */}
          {!isMinimized && (
            <div className="online-users">
              {onlineUsers.map(user => (
                <div key={user.id} className={`user-chip ${user.status}`}>
                  <span className="user-avatar">{user.avatar}</span>
                  <span className="user-name">{user.name}</span>
                  <span className={`status-dot ${user.status}`}></span>
                </div>
              ))}
            </div>
          )}

          {/* Messages Container */}
          {!isMinimized && (
            <>
              <div className="chat-messages" ref={chatContainerRef}>
                {messages.map((msg) => (
                  <div key={msg.id} className={`message ${msg.type}`}>
                    {msg.type === 'system' ? (
                      <div className="system-message">
                        <span className="system-icon">ℹ️</span>
                        {msg.text}
                      </div>
                    ) : (
                      <div className="message-content">
                        <div className="message-header">
                          <span className="message-sender">{msg.sender}</span>
                          <span className="message-time">{formatTime(msg.timestamp)}</span>
                        </div>
                        <div className="message-text">{msg.text}</div>
                      </div>
                    )}
                  </div>
                ))}
                <div ref={messagesEndRef} />
              </div>

              {/* Chat Input */}
              <form className="chat-input-container" onSubmit={handleSendMessage}>
                <button type="button" className="attach-btn" aria-label="Attach File">
                  <AttachFile sx={{ fontSize: 20 }} />
                </button>
                <input
                  type="text"
                  className="chat-input"
                  placeholder="Type a message..."
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                />
                <button type="button" className="emoji-btn" aria-label="Add Emoji">
                  <EmojiEmotions sx={{ fontSize: 20 }} />
                </button>
                <button type="submit" className="send-btn" aria-label="Send Message">
                  <Send sx={{ fontSize: 20 }} />
                </button>
              </form>
            </>
          )}
        </div>
      )}
    </>
  );
};

export default ChatWidget;
