import { useEffect, useRef, useState } from "react";
import { COUNTRIES, matches } from "../data";

const NAV = [["home", "Overview"], ["nations", "Nations"], ["atlas", "World atlas"], ["chronology", "Chronology"]];

export function Header({ active, onSearch }: { active: string; onSearch: () => void }) {
  return <header className="site-header">
    <a className="brand" href="#home">
      <img src="./domus-logo.png" alt="" />
      <span><b>Domus Iagiellonica</b><small>THE 1936 ENCYCLOPAEDIA</small></span>
    </a>
    <nav aria-label="Main navigation">
      {NAV.map(([h, l]) => <a key={h} href={`#${h}`} className={active === h ? "active" : ""}>{l}</a>)}
    </nav>
    <button className="search-toggle" onClick={onSearch} aria-label="Search the encyclopaedia">
      <span aria-hidden="true">⌕</span> <span className="label">Search</span> <kbd>/</kbd>
    </button>
  </header>;
}

export function Footer() {
  return <footer className="site-footer">
    <a href="#home" className="footer-brand">Domus Iagiellonica</a>
    <span>A different inheritance. A world reshaped.</span>
    <span className="footer-links">
      <a href="#about">About this encyclopaedia</a>
      <a href="https://elfindel69.github.io/domus-iagiellonica-pwa/">Main timeline 1549–2026 ↗</a>
    </span>
  </footer>;
}

export function SearchDialog({ onClose }: { onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [q, setQ] = useState("");
  useEffect(() => { ref.current?.showModal(); }, []);
  const list = q.trim() ? COUNTRIES.filter(c => matches(c, q.trim())).sort((a, b) => a.name.localeCompare(b.name)).slice(0, 25) : [];
  return <dialog ref={ref} className="search-dialog" onClose={onClose} onClick={e => { if (e.target === ref.current) onClose(); }}>
    <div className="dialog-head">
      <label htmlFor="global-search">Search the encyclopaedia</label>
      <button onClick={onClose} aria-label="Close search">×</button>
    </div>
    <input id="global-search" type="search" autoFocus value={q} onChange={e => setQ(e.target.value)} placeholder="A nation, capital or leader…" autoComplete="off" />
    <div className="search-results">
      {list.map(c => <a key={c.id} href={`#nation-${c.id}`} onClick={onClose}>{c.name}<small>{c.capital} · {c.headOfState}</small></a>)}
      {q.trim() && !list.length && <p className="empty">No entries found.</p>}
    </div>
  </dialog>;
}

export function PageHead({ kicker, title, children }: { kicker: string; title: string; children?: React.ReactNode }) {
  return <div className="page-head"><span className="eyebrow">{kicker}</span><h1>{title}</h1>{children && <p>{children}</p>}</div>;
}
