import { useEffect, useMemo, useRef, useState } from "react";
import { MAP_GROUPS, MapGroup, byId } from "../data";
import { PageHead } from "./Chrome";

const rgb = (hex: string) => hex.slice(1).match(/../g)!.map(v => parseInt(v, 16));

export default function Atlas() {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [sel, setSel] = useState<MapGroup | null>(null);
  const [zoom, setZoom] = useState(1);
  const [filter, setFilter] = useState("");
  const palette = useMemo(() => MAP_GROUPS.map(g => [g, rgb(g.color)] as const), []);

  useEffect(() => {
    const img = new Image();
    img.src = "./assets/world-1936.png";
    img.onload = () => {
      const cv = canvas.current; if (!cv) return;
      cv.width = img.naturalWidth; cv.height = img.naturalHeight;
      cv.getContext("2d", { willReadFrequently: true })!.drawImage(img, 0, 0);
    };
  }, []);

  const pick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const cv = canvas.current!; const r = cv.getBoundingClientRect();
    const x = Math.floor((e.clientX - r.left) / r.width * cv.width), y = Math.floor((e.clientY - r.top) / r.height * cv.height);
    const px = cv.getContext("2d")!.getImageData(x, y, 1, 1).data;
    let best: MapGroup | null = null, dist = 12 * 12;
    for (const [g, c] of palette) {
      const d = (c[0] - px[0]) ** 2 + (c[1] - px[1]) ** 2 + (c[2] - px[2]) ** 2;
      if (d < dist) { dist = d; best = g; }
    }
    setSel(best);
  };

  const groups = MAP_GROUPS.filter(g => g.label.toLocaleLowerCase().includes(filter.toLocaleLowerCase())).sort((a, b) => a.label.localeCompare(b.label));
  const country = sel?.id ? byId(sel.id) : undefined;

  return <>
    <PageHead kicker="Plate I · Political geography" title="The world atlas">
      Click a coloured territory to identify it, or pick a state from the index. Colonies and mandates share the colour of their metropole.
    </PageHead>
    <div className="atlas-tools">
      <button onClick={() => setZoom(z => Math.min(4, z + .5))} aria-label="Zoom in">+</button>
      <button onClick={() => setZoom(z => Math.max(1, z - .5))} aria-label="Zoom out">−</button>
      <button onClick={() => setZoom(1)}>Reset view</button>
      <span>Scroll inside the map when zoomed</span>
    </div>
    <div className="atlas-layout">
      <div className="atlas-frame"><canvas ref={canvas} onClick={pick} style={{ width: `${zoom * 100}%` }} aria-label="Political map of the world in 1936" /></div>
      <aside className="atlas-detail">
        {sel ? <>
          <span className="eyebrow">Selected</span>
          <h3><span className="swatch" style={{ background: sel.color }} />{sel.label}</h3>
          {country && <p>{country.capital} · {country.status}<br />{country.headOfState}</p>}
          {country && <a className="button" href={`#nation-${country.id}`}>Read the entry ↗</a>}
          <p className="muted">{sel.regions.length} mapped regions</p>
          <div className="territories">{sel.regions.map(r => <span key={r}>{r}</span>)}</div>
        </> : <p className="muted">Select a territory on the map or in the index.</p>}
      </aside>
    </div>
    <section className="block">
      <div className="section-heading"><h2>Index of map groups</h2>
        <input type="search" value={filter} onChange={e => setFilter(e.target.value)} placeholder="Filter…" aria-label="Filter map groups" /></div>
      <div className="legend">{groups.map(g => <button key={g.color} className={sel === g ? "active" : ""} onClick={() => { setSel(g); window.scrollTo({ top: 0, behavior: "smooth" }); }}>
        <span className="swatch" style={{ background: g.color }} />{g.label}</button>)}</div>
    </section>
  </>;
}
