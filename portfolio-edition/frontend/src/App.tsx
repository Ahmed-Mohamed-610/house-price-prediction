import { BrowserRouter, Routes, Route } from "react-router-dom";
import HomePage from "./pages/HomePage";
import ResultPage from "./pages/ResultPage";
import NotFoundPage from "./pages/NotFoundPage";

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <div className="top-bar">
          <div className="brand">
            <span className="brand-icon">G</span><span className="brand-mark">Ghar<span>.</span></span>
            <span className="brand-tag">HOUSING / ML STUDIO</span>
          </div>
        </div>
        <main className="page">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/result" element={<ResultPage />} />
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </main>
        <footer className="foot">Ahmed Khater · Educational ML project · No real-world valuation</footer>
      </div>
    </BrowserRouter>
  );
}
