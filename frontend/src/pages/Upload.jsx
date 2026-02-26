import { useState, useCallback } from "react";
import { api } from "../utils/api";
import { Upload as UploadIcon, FileText, CheckCircle, Loader2 } from "lucide-react";

export default function Upload({ cards, portfolio, setPortfolio, onAnalysis }) {
  const [selectedCard, setSelectedCard] = useState(cards[0]?.id || "");
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const togglePortfolio = (cardId) => {
    setPortfolio((prev) =>
      prev.includes(cardId) ? prev.filter((id) => id !== cardId) : [...prev, cardId]
    );
  };

  const handleFile = useCallback(
    async (file) => {
      if (!selectedCard) {
        setError("Please select which card's statement you're uploading.");
        return;
      }

      setLoading(true);
      setError(null);

      try {
        const effectivePortfolio = portfolio.length > 0 ? portfolio : [selectedCard];
        const result = await api.uploadStatement(file, selectedCard, effectivePortfolio);
        onAnalysis(result.analysis);
      } catch (err) {
        setError(err.message || "Failed to parse statement. Check the file format.");
      } finally {
        setLoading(false);
      }
    },
    [selectedCard, portfolio, onAnalysis]
  );

  return (
    <div className="p-4 md:p-8 max-w-3xl mx-auto">
      <h1 className="text-xl md:text-2xl font-bold mb-2">Upload Statement</h1>
      <p className="text-gray-500 text-sm mb-6 md:mb-8">
        Upload your credit card CSV or PDF statement. We'll parse it, calculate points, and show you where you're leaving money on the table.
      </p>

      {/* Step 1: Portfolio */}
      <div className="bg-dark-800 rounded-xl p-6 border border-dark-700 mb-4">
        <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
          Step 1 — Cards in your wallet
        </h3>
        <div className="flex flex-wrap gap-2">
          {cards.map((card) => {
            const selected = portfolio.includes(card.id);
            return (
              <button
                key={card.id}
                onClick={() => togglePortfolio(card.id)}
                className={`px-3 py-2 rounded-lg text-xs font-medium transition-all border ${
                  selected
                    ? "border-blue-500/50 bg-blue-500/10 text-white"
                    : "border-dark-700 bg-dark-900 text-gray-500 hover:text-gray-300"
                }`}
              >
                {selected && <CheckCircle className="w-3 h-3 inline mr-1" />}
                {card.name}
              </button>
            );
          })}
        </div>
      </div>

      {/* Step 2: Which card */}
      <div className="bg-dark-800 rounded-xl p-6 border border-dark-700 mb-4">
        <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
          Step 2 — Statement is from which card?
        </h3>
        <div className="flex flex-wrap gap-2">
          {cards.map((card) => (
            <button
              key={card.id}
              onClick={() => setSelectedCard(card.id)}
              className={`px-3 py-2 rounded-lg text-xs font-medium transition-all border ${
                selectedCard === card.id
                  ? "text-white"
                  : "border-dark-700 bg-dark-900 text-gray-500 hover:text-gray-300"
              }`}
              style={
                selectedCard === card.id
                  ? { borderColor: card.color, backgroundColor: card.color + "30" }
                  : {}
              }
            >
              {card.name}
            </button>
          ))}
        </div>
      </div>

      {/* Step 3: Upload */}
      <div
        onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
        onDragLeave={() => setDragActive(false)}
        onDrop={(e) => { e.preventDefault(); setDragActive(false); if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]); }}
        onClick={() => !loading && document.getElementById("file-input").click()}
        className={`bg-dark-800 rounded-xl p-8 md:p-12 border-2 border-dashed transition-all cursor-pointer text-center ${
          dragActive ? "border-blue-500 bg-blue-500/5" : "border-dark-700 hover:border-dark-600"
        } ${loading ? "opacity-50 pointer-events-none" : ""}`}
      >
        {loading ? (
          <Loader2 className="w-10 h-10 text-blue-400 mx-auto mb-3 animate-spin" />
        ) : (
          <UploadIcon className="w-10 h-10 text-gray-600 mx-auto mb-3" />
        )}
        <h3 className="text-base font-semibold text-gray-300 mb-1">
          {loading ? "Analyzing statement..." : "Drop your CSV/PDF statement here"}
        </h3>
        <p className="text-xs text-gray-500 mb-4">
          Supports HDFC, ICICI, Axis, SBI, Amex, Kotak exports
        </p>
        {!loading && (
          <button className="bg-blue-600 text-white px-5 py-2 rounded-lg text-sm font-semibold hover:bg-blue-500 transition">
            Choose File
          </button>
        )}
        <input
          id="file-input"
          type="file"
          accept=".csv,.txt,.pdf"
          className="hidden"
          onChange={(e) => e.target.files[0] && handleFile(e.target.files[0])}
        />
      </div>

      {error && (
        <div className="mt-4 bg-red-500/10 border border-red-500/30 rounded-lg p-3 text-red-400 text-sm">
          {error}
        </div>
      )}

      {/* Format hint */}
      <div className="mt-6 bg-dark-800 rounded-xl p-5 border border-dark-700">
        <h4 className="text-xs text-gray-500 font-semibold uppercase tracking-wider mb-2">
          Expected CSV Format
        </h4>
        <code className="text-xs text-gray-400 font-mono leading-relaxed block">
          Date, Description, Amount<br />
          01/02/2026, SWIGGY ORDER, 450<br />
          02/02/2026, AMAZON.IN, 2999<br />
          03/02/2026, SHELL PETROL, 3500
        </code>
      </div>
    </div>
  );
}
