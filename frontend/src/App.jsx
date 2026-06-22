import { useState } from "react";
import "./App.css";

function App() {
  const [question, setQuestion] = useState("");
  const [ticker, setTicker] = useState("AAPL");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Hi, I’m your SEC filing assistant. Ask me about Apple, Microsoft, NVIDIA, Amazon, or Meta filings.",
      sources: [],
    },
  ]);
  const [loading, setLoading] = useState(false);

  async function askQuestion() {
    if (!question.trim()) return;

    const userMessage = {
      role: "user",
      content: question,
      sources: [],
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    const currentQuestion = question;
    setQuestion("");

    try {
      const response = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: currentQuestion,
          ticker,
        }),
      });

      const data = await response.json();

      const assistantMessage = {
        role: "assistant",
        content: data.answer,
        sources: data.sources || [],
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Something went wrong. Make sure the FastAPI backend is running.",
          sources: [],
        },
      ]);
    }

    setLoading(false);
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      askQuestion();
    }
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div>
          <h2>Enterprise RAG</h2>
          <p>SEC Filing Assistant</p>
        </div>

        <div className="filter-card">
          <label>Ticker filter</label>
          <input
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            placeholder="AAPL"
          />
          <small>Examples: AAPL, MSFT, NVDA, AMZN, META</small>
        </div>
      </aside>

      <main className="chat">
        <header className="chat-header">
          <div>
            <h1>SEC Filing Chat</h1>
            <p>Ask questions grounded in retrieved 10-K chunks.</p>
          </div>
          <span className="status">Local RAG API</span>
        </header>

        <section className="messages">
          {messages.map((message, index) => (
            <div key={index} className={`message-row ${message.role}`}>
              <div className="avatar">
                {message.role === "user" ? "You" : "AI"}
              </div>

              <div className="bubble">
                <p>{message.content}</p>

                {message.sources.length > 0 && (
                  <div className="sources">
                    <strong>Sources</strong>
                    {message.sources.map((source, sourceIndex) => (
                      <div key={sourceIndex} className="source">
                        {source.source_file}
                        <br />
                        <span>{source.chunk_id}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="message-row assistant">
              <div className="avatar">AI</div>
              <div className="bubble typing">Searching filings and drafting answer...</div>
            </div>
          )}
        </section>

        <footer className="composer">
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask: What risks did Apple mention about suppliers?"
          />
          <button onClick={askQuestion} disabled={loading || !question.trim()}>
            Ask
          </button>
        </footer>
      </main>
    </div>
  );
}

export default App;