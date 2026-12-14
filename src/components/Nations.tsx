import { useState } from "react";
import { COUNTRIES, REGIONS, matches } from "../data";
import { PageHead } from "./Chrome";

export default function Nations() {
  const [q, setQ] = useState("");
  const [region, setRegion] = useState("");
  const [onlyDossiers, setOnlyDossiers] = useState(false);
  const list = COUNTRIES.filter(c => (!region || c.region === region) && (!onlyDossiers || c.dossier) && (!q || matches(c, q)));
  return <>
    <PageHead kicker="The register" title="Nations & administrations">
      Governments, capitals and rulers at the opening of the 1936 campaign, following the canonical 1936 leader register.
    </PageHead>
    <div className="filters">
      <input type="search" value={q} onChange={e => setQ(e.target.value)} placeholder="Search nations, capitals, leaders…" aria-label="Search nations" />
      <select value={region} onChange={e => setRegion(e.target.value)} aria-label="Filter by region">
        <option value="">All regions</option>{REGIONS.map(r => <option key={r}>{r}</option>)}
      </select>
      <label className="check"><input type="checkbox" checked={onlyDossiers} onChange={e => setOnlyDossiers(e.target.checked)} /> Dossiers only</label>
      <span className="count">{list.length} of {COUNTRIES.length} entries</span>
    </div>
    {REGIONS.filter(r => list.some(c => c.region === r)).map(r => <section key={r} className="region-block">
      <h2 className="region-title">{r}</h2>
      <div className="nation-grid">
        {list.filter(c => c.region === r).sort((a, b) => a.name.localeCompare(b.name)).map(c =>
          <a key={c.id} className={`nation${c.dossier ? " has-dossier" : ""}`} href={`#nation-${c.id}`}>
            <span className="status">{c.status}</span>
            {c.dossier && <span className="badge">Dossier</span>}
            <h3>{c.name}</h3>
            <p>{c.capital}</p>
            <dl><dt>Head of state</dt><dd>{c.headOfState}</dd>{c.government !== c.headOfState && <><dt>Government</dt><dd>{c.government}</dd></>}</dl>
          </a>)}
      </div>
    </section>)}
    {!list.length && <p className="empty">No entries match these filters.</p>}
  </>;
}
