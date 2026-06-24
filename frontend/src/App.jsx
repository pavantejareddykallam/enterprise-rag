import { useEffect, useRef, useState } from "react";
import "./App.css";

const tickers = ["AAPL", "MSFT", "NVDA", "AMZN", "META"];

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function formatMessage(text) {
  return text.split("\n").map((line, index) => {
    const cleanLine = line.trim();

    if (!cleanLine) return <br key={index} />;

    if (cleanLine.startsWith("# ")) {
      return (
        <h2 key={index} className="ai-main-heading">
          {cleanLine.replace("# ", "")}
        </h2>
      );
    }

    if (cleanLine.startsWith("## ")) {
      return (
        <h3 key={index} className="ai-sub-heading">
          {cleanLine.replace("## ", "")}
        </h3>
      );
    }

    const parts = cleanLine.split(/(\*\*.*?\*\*)/g);

    return (
      <p key={index}>
        {parts.map((part, i) =>
          part.startsWith("**") && part.endsWith("**") ? (
            <strong key={i}>{part.slice(2, -2)}</strong>
          ) : (
            part
          )
        )}
      </p>
    );
  });
}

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
  const bottomRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  function askSample(sample) {
    setQuestion(sample);
    textareaRef.current?.focus();
  }

  async function askQuestion() {
    const cleanQuestion = question.trim();
    if (!cleanQuestion || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: cleanQuestion, sources: [] },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: cleanQuestion, ticker }),
      });

      if (!response.ok) throw new Error("Request failed");

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer || "No answer returned.",
          sources: data.sources || [],
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            "Something went wrong. Make sure the FastAPI backend is running.",
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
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
        <div className="brand">
          <h2>Enterprise RAG</h2>
          <p>SEC Filing Assistant</p>
        </div>

        <div className="panel">
          <label>Ticker</label>

          <div className="ticker-grid">
            {tickers.map((item) => (
              <button
                key={item}
                type="button"
                className={ticker === item ? "ticker active" : "ticker"}
                onClick={() => setTicker(item)}
              >
                {item}
              </button>
            ))}
          </div>

          <input
            value={ticker}
            onChange={(e) => setTicker(e.target.value.toUpperCase())}
            placeholder="AAPL"
            className="ticker-input"
          />
        </div>

        <div className="panel">
          <label>Example questions</label>

          <button
            type="button"
            className="sample"
            onClick={() => askSample("What risks did the company mention?")}
          >
            What risks did the company mention?
          </button>

          <button
            type="button"
            className="sample"
            onClick={() =>
              askSample("What does the filing say about revenue?")
            }
          >
            What does the filing say about revenue?
          </button>

          <button
            type="button"
            className="sample"
            onClick={() =>
              askSample("Summarize the company’s business strategy.")
            }
          >
            Summarize the business strategy.
          </button>
        </div>
      </aside>

      <main className="chat">
        <header className="chat-header">
          <div>
            <h1>SEC Filing Chat</h1>
            <p>Currently searching: {ticker}</p>
          </div>
        </header>

        <section className="messages">
          {messages.map((message, index) => (
            <div key={index} className={`message-row ${message.role}`}>
              <div className="bubble">
                <div className="message-content">
                  {formatMessage(message.content)}
                </div>

                {message.sources.length > 0 && (
                  <div className="sources">
                    <strong>Sources</strong>

                    {message.sources.map((source, sourceIndex) => (
                      <div key={sourceIndex} className="source">
                        <span>{source.source_file}</span>
                        <small>{source.chunk_id}</small>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="message-row assistant">
              <div className="bubble typing">
                Searching filings and drafting answer...
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </section>

        <footer className="composer">
          <textarea
            ref={textareaRef}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask anything"
          />

          <button
            type="button"
            className="send-button"
            onClick={askQuestion}
            disabled={loading || !question.trim()}
            aria-label="Send message"
          >
            ↑
          </button>
        </footer>
      </main>
    </div>
  );
}

export default App;