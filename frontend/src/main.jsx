import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Send, Trash2 } from 'lucide-react';
import './style.css';

const API_BASE = 'http://localhost:8000';

function App() {
  const [topic, setTopic] = useState('linear regression');
  const [level, setLevel] = useState('beginner');
  const [answer, setAnswer] = useState('');
  const [history, setHistory] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function invokeChain(event) {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await fetch(`${API_BASE}/invoke`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic, level }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Request failed');
      }

      setAnswer(data.answer);
      setHistory(data.chat_history);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function clearMemory() {
    await fetch(`${API_BASE}/memory`, { method: 'DELETE' });
    setHistory('');
    setAnswer('');
  }

  return (
    <main className="container">
      <section className="card">
        <h1>LCEL Chain Demo</h1>
        <p className="subtitle">Pipeline: prompt | model | output parser, with complete chat stored in buffer memory.</p>

        <form onSubmit={invokeChain} className="form">
          <label>
            Topic
            <input value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="e.g. decision trees" required />
          </label>

          <label>
            Level
            <input value={level} onChange={(e) => setLevel(e.target.value)} placeholder="e.g. beginner, intermediate, advanced" required />
          </label>

          <button disabled={loading} type="submit">
            <Send size={18} /> {loading ? 'Generating...' : 'Invoke Chain'}
          </button>
        </form>

        {error && <div className="error">{error}</div>}
      </section>

      <section className="card">
        <h2>Latest Answer</h2>
        <pre>{answer || 'No answer yet.'}</pre>
      </section>

      <section className="card">
        <div className="row">
          <h2>Buffer Memory</h2>
          <button className="secondary" onClick={clearMemory}><Trash2 size={16} /> Clear</button>
        </div>
        <pre>{history || 'Memory is empty.'}</pre>
      </section>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
