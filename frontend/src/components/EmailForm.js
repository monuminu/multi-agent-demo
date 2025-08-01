import React, { useState } from 'react';

const EmailForm = ({ onSubmit, disabled }) => {
  const [email, setEmail] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (email.trim()) {
      onSubmit(email);
    }
  };

  return (
    <div className="email-form">
      <h2>Submit Your Card Issue</h2>
      <form onSubmit={handleSubmit}>
        <textarea
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="Type your email here..."
          rows={6}
          disabled={disabled}
          required
          style={{
            backgroundColor: 'var(--bg-primary)',
            color: 'var(--text-primary)',
            borderColor: 'var(--border-color)'
          }}
        />
        <button 
          type="submit" 
          disabled={disabled}
          style={{
            backgroundColor: disabled ? 'var(--text-secondary)' : 'var(--accent-color)',
            color: 'white'
          }}
        >
          {disabled ? 'Processing...' : 'Submit'}
        </button>
      </form>
    </div>
  );
};

export default EmailForm;