const BASE = "/api";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || "Request failed");
  }
  return res.json();
}

export const api = {
  // Cards
  getCards: () => request("/cards"),
  updatePortfolio: (cardIds) =>
    request("/cards/portfolio", {
      method: "PUT",
      body: JSON.stringify({ card_ids: cardIds }),
    }),

  // Statements
  uploadStatement: (file, cardId, portfolioCardIds) => {
    const form = new FormData();
    form.append("file", file);
    form.append("card_id", cardId);
    form.append("portfolio_card_ids", portfolioCardIds.join(","));
    return fetch(`${BASE}/statements/upload`, { method: "POST", body: form }).then(
      (r) => {
        if (!r.ok) throw new Error("Upload failed");
        return r.json();
      }
    );
  },
  getStatements: () => request("/statements"),
  getStatementAnalysis: (id) => request(`/statements/${id}`),

  // Chat
  sendMessage: (message) =>
    request("/chat", { method: "POST", body: JSON.stringify({ message }) }),
  getChatHistory: () => request("/chat/history"),
  clearChatHistory: () => request("/chat/history", { method: "DELETE" }),

  // Deals
  getDeals: () => request("/deals"),
  createDeal: (deal) =>
    request("/deals", { method: "POST", body: JSON.stringify(deal) }),
  deleteDeal: (id) => request(`/deals/${id}`, { method: "DELETE" }),
};
