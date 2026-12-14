import { useEffect, useState } from "react";
import { Header, Footer, SearchDialog } from "./components/Chrome";
import Home from "./components/Home";
import Nations from "./components/Nations";
import NationPage from "./components/NationPage";
import Atlas from "./components/Atlas";
import Chronology from "./components/Chronology";
import About from "./components/About";
import { byId } from "./data";

const SITE = "Domus Iagiellonica";
const readHash = () => decodeURIComponent(window.location.hash.slice(1));

/** Routes are plain #names (#nations, #atlas, #chronology, #about, #nation-<id>[/<section>]),
 *  so the build works from any static folder without server rewrites. */
export default function App() {
  const [hash, setHash] = useState(readHash);
  const [searchOpen, setSearchOpen] = useState(false);
  useEffect(() => {
    const onChange = () => setHash(readHash());
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const typing = (e.target as HTMLElement)?.closest("input,textarea,select");
      if (e.key === "/" && !typing) { e.preventDefault(); setSearchOpen(true); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const [route, sub] = hash.split("/");
  const page = route.startsWith("nation-") ? "nation" : route || "home";
  const nationId = page === "nation" ? route.slice(7) : "";

  useEffect(() => {
    const titles: Record<string, string> = { nations: "Nations", atlas: "World atlas", chronology: "Chronology", about: "About" };
    document.title = page === "nation" ? `${byId(nationId)?.name ?? "Entry"} · ${SITE} 1936`
      : titles[page] ? `${titles[page]} · ${SITE} 1936` : `${SITE} — Encyclopaedia 1936`;
    if (!sub) window.scrollTo(0, 0);
  }, [page, nationId, sub]);

  let body;
  if (page === "nation") body = <NationPage key={nationId} id={nationId} section={sub} />;
  else if (page === "nations") body = <Nations />;
  else if (page === "atlas") body = <Atlas />;
  else if (page === "chronology") body = <Chronology />;
  else if (page === "about") body = <About />;
  else body = <Home />;

  return <>
    <Header active={page === "nation" ? "nations" : page} onSearch={() => setSearchOpen(true)} />
    <div className="datebar"><span>An alternate history · A Hearts of Iron IV mod</span><span>Reference date <b>1 January 1936</b></span></div>
    <main id="main">{body}</main>
    <Footer />
    {searchOpen && <SearchDialog onClose={() => setSearchOpen(false)} />}
  </>;
}
