import { useState, useEffect } from "react";
import { api } from "../utils/api";
import { Tag, Plus, X, Percent } from "lucide-react";

export default function Deals({ cards }) {
  const [deals, setDeals] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    card_id: "",
    title: "",
    description: "",
    merchant: "",
    category: "",
    discount_type: "cashback",
    discount_value: 0,
    min_spend: 0,
    max_discount: 0,
  });

  useEffect(() => {
    api.getDeals().then(setDeals).catch(console.error);
  }, []);

  const handleSubmit = async () => {
    if (!form.title) return;
    try {
      await api.createDeal(form);
      const updated = await api.getDeals();
      setDeals(updated);
      setShowForm(false);
      setForm({ card_id: "", title: "", description: "", merchant: "", category: "", discount_type: "cashback", discount_value: 0, min_spend: 0, max_discount: 0 });
    } catch (err) {
      console.error(err);
    }
  };

  const handleDelete = async (id) => {
    await api.deleteDeal(id);
    setDeals((prev) => prev.filter((d) => d.id !== id));
  };

  const getCardName = (cardId) => cards.find((c) => c.id === cardId)?.name || "Any Card";

  return (
    <div className="p-4 md:p-8 max-w-4xl mx-auto">
      <div className="flex justify-between items-center mb-6 md:mb-8">
        <div>
          <h1 className="text-xl md:text-2xl font-bold">Deal Tracker</h1>
          <p className="text-gray-500 text-xs md:text-sm">Track active card offers to maximize rewards.</p>
        </div>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-blue-500 transition flex items-center gap-2"
        >
          <Plus className="w-4 h-4" /> Add Deal
        </button>
      </div>

      {/* Add Deal Form */}
      {showForm && (
        <div className="bg-dark-800 rounded-xl p-6 border border-dark-700 mb-6">
          <h3 className="text-sm font-semibold text-gray-400 mb-4">New Deal</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <input
              placeholder="Deal title (e.g., 10x on Amazon)"
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              className="md:col-span-2 bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-blue-500/50"
            />
            <select
              value={form.card_id}
              onChange={(e) => setForm({ ...form, card_id: e.target.value })}
              className="bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none"
            >
              <option value="">Any Card</option>
              {cards.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
            <input
              placeholder="Merchant (e.g., Amazon)"
              value={form.merchant}
              onChange={(e) => setForm({ ...form, merchant: e.target.value })}
              className="bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-sm text-gray-200 placeholder-gray-500 focus:outline-none"
            />
            <input
              placeholder="Description"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="md:col-span-2 bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-sm text-gray-200 placeholder-gray-500 focus:outline-none"
            />
            <select
              value={form.discount_type}
              onChange={(e) => setForm({ ...form, discount_type: e.target.value })}
              className="bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-sm text-gray-200 focus:outline-none"
            >
              <option value="cashback">Cashback</option>
              <option value="discount">Discount</option>
              <option value="points_multiplier">Points Multiplier</option>
            </select>
            <input
              type="number"
              placeholder="Value (% or multiplier)"
              value={form.discount_value || ""}
              onChange={(e) => setForm({ ...form, discount_value: parseFloat(e.target.value) || 0 })}
              className="bg-dark-900 border border-dark-700 rounded-lg px-3 py-2 text-sm text-gray-200 placeholder-gray-500 focus:outline-none"
            />
          </div>
          <div className="flex gap-2 mt-4">
            <button onClick={handleSubmit} className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-blue-500">
              Save Deal
            </button>
            <button onClick={() => setShowForm(false)} className="text-gray-400 px-4 py-2 rounded-lg text-sm hover:bg-dark-700">
              Cancel
            </button>
          </div>
        </div>
      )}

      {/* Deals List */}
      {deals.length === 0 ? (
        <div className="text-center py-20">
          <Tag className="w-12 h-12 text-gray-600 mx-auto mb-4" />
          <h3 className="text-gray-400 font-semibold mb-2">No deals tracked yet</h3>
          <p className="text-gray-500 text-sm">Add credit card offers and promotions to track them.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {deals.map((deal) => (
            <div key={deal.id} className="bg-dark-800 rounded-xl p-4 md:p-5 border border-dark-700 flex justify-between items-start gap-2">
              <div className="flex gap-3 md:gap-4 items-start min-w-0">
                <div className="w-9 h-9 md:w-10 md:h-10 rounded-lg bg-green-500/10 flex items-center justify-center flex-shrink-0">
                  <Percent className="w-4 h-4 md:w-5 md:h-5 text-green-400" />
                </div>
                <div className="min-w-0">
                  <h4 className="text-xs md:text-sm font-semibold text-gray-200 truncate">{deal.title}</h4>
                  <div className="text-[11px] md:text-xs text-gray-500 mt-1 flex flex-wrap gap-x-3 gap-y-0.5">
                    <span>{getCardName(deal.card_id)}</span>
                    {deal.merchant && <span>• {deal.merchant}</span>}
                    {deal.discount_value > 0 && (
                      <span className="text-green-400">
                        {deal.discount_type === "points_multiplier"
                          ? `${deal.discount_value}x points`
                          : `${deal.discount_value}% ${deal.discount_type}`}
                      </span>
                    )}
                  </div>
                  {deal.description && (
                    <p className="text-xs text-gray-400 mt-2">{deal.description}</p>
                  )}
                </div>
              </div>
              <button
                onClick={() => handleDelete(deal.id)}
                className="text-gray-600 hover:text-red-400 transition p-1"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
