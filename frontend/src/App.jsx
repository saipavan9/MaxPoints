import { Routes, Route, NavLink, useNavigate } from "react-router-dom";
import { useState, useEffect } from "react";
import { api } from "./utils/api";
import Dashboard from "./pages/Dashboard";
import Upload from "./pages/Upload";
import Chat from "./pages/Chat";
import Deals from "./pages/Deals";
import { CreditCard, Upload as UploadIcon, MessageCircle, Tag, Zap } from "lucide-react";

export default function App() {
  const [cards, setCards] = useState([]);
  const [portfolio, setPortfolio] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    api.getCards().then(setCards).catch(console.error);
  }, []);

  const handleAnalysis = (data) => {
    setAnalysis(data);
    navigate("/");
  };

  const navItems = [
    { to: "/", icon: Zap, label: "Dashboard" },
    { to: "/upload", icon: UploadIcon, label: "Upload" },
    { to: "/chat", icon: MessageCircle, label: "Advisor" },
    { to: "/deals", icon: Tag, label: "Deals" },
  ];

  return (
    <div className="min-h-screen bg-dark-900">
      {/* Sidebar — hidden on mobile */}
      <aside className="hidden md:flex fixed left-0 top-0 h-full w-16 bg-dark-800 border-r border-dark-700 flex-col items-center py-6 z-50">
        <div className="mb-8">
          <CreditCard className="w-7 h-7 text-blue-500" />
        </div>
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              `w-10 h-10 rounded-lg flex items-center justify-center mb-3 transition-all group relative ${
                isActive
                  ? "bg-blue-500/20 text-blue-400"
                  : "text-gray-500 hover:text-gray-300 hover:bg-dark-700"
              }`
            }
          >
            <Icon className="w-5 h-5" />
            <span className="absolute left-14 bg-dark-700 text-gray-200 text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none">
              {label}
            </span>
          </NavLink>
        ))}
      </aside>

      {/* Bottom nav — mobile only */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-dark-800 border-t border-dark-700 flex justify-around items-center h-16 z-50 safe-bottom">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              `flex flex-col items-center justify-center gap-1 flex-1 h-full transition-all ${
                isActive
                  ? "text-blue-400"
                  : "text-gray-500"
              }`
            }
          >
            <Icon className="w-5 h-5" />
            <span className="text-[10px] font-medium">{label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Main Content */}
      <main className="md:ml-16 min-h-screen pb-16 md:pb-0">
        <Routes>
          <Route
            path="/"
            element={<Dashboard analysis={analysis} cards={cards} />}
          />
          <Route
            path="/upload"
            element={
              <Upload
                cards={cards}
                portfolio={portfolio}
                setPortfolio={setPortfolio}
                onAnalysis={handleAnalysis}
              />
            }
          />
          <Route path="/chat" element={<Chat cards={cards} />} />
          <Route path="/deals" element={<Deals cards={cards} />} />
        </Routes>
      </main>
    </div>
  );
}
