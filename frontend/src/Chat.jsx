import React, { useState, useEffect, useRef } from 'react';
import { db } from './firebase';
import { collection, addDoc, query, orderBy, onSnapshot, serverTimestamp, where } from 'firebase/firestore';

const sessionStartTime = new Date();

const Chat = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const chatEndRef = useRef(null);

  useEffect(() => {
    const q = query(
      collection(db, "messages"),
      where("createdAt", ">", sessionStartTime), 
      orderBy("createdAt", "asc")
    );

    const unsubscribe = onSnapshot(q, (snapshot) => {
      setMessages(snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() })));
    });

    return () => unsubscribe();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleQuickAction = async (actionText) => {
    await addDoc(collection(db, "messages"), {
      text: actionText,
      sender: "user",
      createdAt: serverTimestamp()
    });
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (input.trim() === '') return;

    await addDoc(collection(db, "messages"), {
      text: input,
      sender: "user",
      createdAt: serverTimestamp()
    });
    setInput('');
  };

  const renderMessageContent = (msg) => {
    // Check if it's a greeting to show inline buttons
    if (msg.type === 'greeting') {
      return (
        <>
          <div className="message-bubble">{msg.text}</div>
          <div className="quick-actions-inline">
            <button onClick={() => handleQuickAction("Query Listing")} className="btn-inline-action primary">
              <span className="icon">🔍</span> Query Listing
            </button>
            <button onClick={() => handleQuickAction("Book a Listing")} className="btn-inline-action">
              <span className="icon">⭐</span> Book a Listing
            </button>
            <button onClick={() => handleQuickAction("Review a Listing")} className="btn-inline-action">
              <span className="icon">📝</span> Review a Listing
            </button>
          </div>
        </>
      );
    }

    // Render Listings
    if (msg.type === 'listings' && msg.data && msg.data.length > 0) {
      return (
        <>
          <div className="message-bubble">{msg.text}</div>
          <div className="cards-container">
            {msg.data.map(listing => (
              <div key={listing.id} className="listing-card">
                <img src={listing.imageUrl || "https://images.unsplash.com/photo-1502672260266-1c1de2d9d000?w=500&h=300&fit=crop"} alt={listing.title} className="listing-img" />
                <div className="listing-content">
                  <h3 className="listing-title">{listing.title}</h3>
                  <div className="listing-meta">
                    <span className="listing-rating">★ {listing.rating || '4.9'}</span>
                    <span>{listing.location || 'Paris, France'}</span>
                    <span>• {listing.guests || 2} guests</span>
                  </div>
                  <div className="listing-footer">
                    <div className="listing-price">${listing.price || 120} <span>/night</span></div>
                    <button className="btn-details" onClick={() => handleQuickAction(`Book a Listing`)}>Details</button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </>
      );
    }

    // Render Booking Success
    if (msg.type === 'booking_success' && msg.data) {
      const d = msg.data;
      return (
        <>
          <div className="message-bubble">{msg.text}</div>
          <div className="cards-container">
            <div className="boarding-pass">
              <div className="bp-header">
                <div>
                  <div className="bp-title">Reservation Confirmed ✅</div>
                  <div className="bp-loc">Listing ID: {d.listingId}</div>
                </div>
              </div>
              <div className="bp-divider"></div>
              <div className="bp-details">
                <strong>Check-In:</strong> {d.checkIn}<br />
                <strong>Check-Out:</strong> {d.checkOut}<br />
                <strong>Status:</strong> ✅ Confirmed
              </div>
              <button className="btn-pass">
                <span className="icon">🏠</span> View Reservation
              </button>
            </div>
          </div>
        </>
      );
    }

    // Default text message
    return <div className="message-bubble">{msg.text}</div>;
  };

  return (
    <div className="app-container">
      {/* Header */}
      <div className="app-header">
        <h1>AI Agent - Listing Actions</h1>
        <p>Online</p>
      </div>

      {/* Chat Area */}
      <div className="chat-history">
        {messages.length === 0 && (
          <div style={{textAlign: 'center', marginTop: '40px', color: '#8A8D9B'}}>
            Send "Hi" to start the conversation!
          </div>
        )}
        {messages.map((msg) => (
          <div key={msg.id} className={`message-row ${msg.sender === 'ai' ? 'agent' : 'user'}`}>
            {msg.sender === 'agent' || msg.sender === 'ai' ? (
              <div className="agent-avatar">👤</div>
            ) : null}
            <div style={{display: 'flex', flexDirection: 'column'}}>
              {renderMessageContent(msg)}
            </div>
          </div>
        ))}
        <div ref={chatEndRef} />
      </div>

      {/* Input Area */}
      <form onSubmit={sendMessage} className="input-area">
        <div className="input-container">
          <button type="button" className="btn-add" onClick={() => handleQuickAction("Hi")}>+</button>
          <input 
            value={input} 
            onChange={(e) => setInput(e.target.value)}
            placeholder="What can I assist you?" 
          />
          <button type="submit" className="btn-send">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M2.01 21L23 12L2.01 3L2 10l15 2-15 2z" fill="currentColor"/>
            </svg>
          </button>
        </div>
      </form>
    </div>
  );
};

export default Chat;