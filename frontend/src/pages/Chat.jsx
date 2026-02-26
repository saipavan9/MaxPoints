import { useState, useEffect, useRef } from "react";
import { api } from "../utils/api";
import { Send, Trash2, Bot, User, Loader2 } from "lucide-react";

const QUICK_PROMPTS = [
  "What's the best card for dining?",
  "Which card for Amazon shopping?",
  "How much are my HDFC points worth?",
  "Best card for travel bookings?",
  "Which card for grocery shopping?",
  "How to maximize rewards on fuel?",
];

export default function Chat({ cards }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    api.getChatHistory().then(setMessages).catch(console.error);
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async (text) => {
    const msg = text || input.trim();
    if (!msg || loading) return;

    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: msg, id: Date.now() }]);
    setLoading(true);

    try {
      const { reply } = await api.sendMessage(msg);
      setMessages((prev) => [...prev, { role: "assistant", content: reply, id: Date.now() + 1 }]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Sorry, something went wrong. Please try again.", id: Date.now() + 1 },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const clearHistory = async () => {
    await api.clearChatHistory();
    setMessages([]);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)] md:h-screen">
      {/* Header */}
      <div className="bg-dark-800 border-b border-dark-700 px-4 md:px-6 py-3 md:py-4 flex justify-between items-center">
        <div>
          <h1 className="text-lg font-bold flex items-center gap-2">
            <Bot className="w-5 h-5 text-blue-400" />
            Card Advisor
          </h1>
          <p className="text-xs text-gray-500">Ask me about the best card for any spend</p>
        </div>
        <button
          onClick={clearHistory}
          className="text-gray-500 hover:text-red-400 transition p-2 rounded-lg hover:bg-dark-700"
          title="Clear history"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-4">
        {messages.length === 0 && (
          <div className="text-center mt-20">
            <Bot className="w-12 h-12 text-gray-600 mx-auto mb-4" />
            <h3 className="text-gray-400 font-semibold mb-2">Your Card Rewards Advisor</h3>
            <p className="text-gray-500 text-sm mb-6 max-w-md mx-auto">
              I know the reward structures of all major Indian credit cards. Ask me which card to use, how to maximize points, or about current deals.
            </p>
            <div className="flex flex-wrap gap-2 justify-center max-w-lg mx-auto">
              {QUICK_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  onClick={() => sendMessage(prompt)}
                  className="text-xs bg-dark-800 border border-dark-700 text-gray-400 px-3 py-2 rounded-lg hover:bg-dark-700 hover:text-gray-200 transition"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex gap-3 ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            {msg.role === "assistant" && (
              <div className="w-7 h-7 rounded-lg bg-blue-500/20 flex items-center justify-center flex-shrink-0 mt-1">
                <Bot className="w-4 h-4 text-blue-400" />
              </div>
            )}
            <div
              className={`max-w-[85%] md:max-w-xl rounded-xl px-4 py-3 text-sm leading-relaxed ${
                msg.role === "user"
                  ? "bg-blue-600 text-white"
                  : "bg-dark-800 border border-dark-700 text-gray-200"
              }`}
              style={{ whiteSpace: "pre-wrap" }}
            >
              {msg.content}
            </div>
            {msg.role === "user" && (
              <div className="w-7 h-7 rounded-lg bg-gray-600/20 flex items-center justify-center flex-shrink-0 mt-1">
                <User className="w-4 h-4 text-gray-400" />
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="flex gap-3">
            <div className="w-7 h-7 rounded-lg bg-blue-500/20 flex items-center justify-center flex-shrink-0">
              <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />
            </div>
            <div className="bg-dark-800 border border-dark-700 rounded-xl px-4 py-3">
              <div className="flex gap-1">
                <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="bg-dark-800 border-t border-dark-700 p-3 md:p-4">
        <div className="max-w-3xl mx-auto flex gap-2 md:gap-3">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            placeholder="Ask about best card, points value, deals..."
            className="flex-1 bg-dark-900 border border-dark-700 rounded-lg px-3 md:px-4 py-2.5 md:py-3 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-blue-500/50"
            disabled={loading}
          />
          <button
            onClick={() => sendMessage()}
            disabled={loading || !input.trim()}
            className="bg-blue-600 text-white px-4 rounded-lg hover:bg-blue-500 transition disabled:opacity-30 disabled:cursor-not-allowed"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
