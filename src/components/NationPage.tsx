import { useEffect, useState } from "react";
import { Block, Country, Dossier, MAP_GROUPS, byId, loadDossier } from "../data";

const src = (p: string) => `./${p}`;

function Table({ rows }: { rows: string[][] }) {
  return <div className="table-wrap"><table>
    <thead><tr>{rows[0].map((c, i) => <th key={i} scope="col">{c}</th>)}</tr></thead>
    <tbody>{rows.slice(1).map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}>{c}</td>)}</tr>)}</tbody>
  </table></div>;
}

function BlockView({ b }: { b: Block }) {
  switch (b.t) {
    case "p": return <p>{b.text}</p>;
    case "h": return <h3>{b.text}</h3>;
    case "caption": return <p className="caption">{b.text}</p>;
    case "note": return <div className="note">{b.text}</div>;
    case "table": return <Table rows={b.rows} />;
    case "figure": return <figure className="figure">
      <a href={src(b.src)} target="_blank" rel="noopener"><img src={src(b.src)} alt={b.alt} loading="lazy" /></a>
      <figcaption>{b.caption} · <a href={src(b.src)} target="_blank" rel="noopener">Full size ↗</a></figcaption>
    </figure>;
    case "profile": return <div className="profile">
      {b.portrait ? <img className="portrait" src={src(b.portrait)} alt={`Portrait of ${b.name}`} loading="lazy" />
        : <div className="portrait placeholder" aria-hidden="true">♛</div>}
      <div>
        <span className="eyebrow">{b.eyebrow}</span>
        <p className="profile-name">{b.name}</p>
        {b.lines.length > 0 && <p>{b.lines.map((l, i) => <span key={i}>{l}<br /></span>)}</p>}
        {b.flag && <img className="path-flag" src={src(b.flag)} alt={b.flagAlt ?? ""} loading="lazy" />}
      </div>
    </div>;
  }
}

function Facts({ c, d }: { c: Country; d?: Dossier }) {
  const facts: [string, string][] = d?.facts ?? [["Capital", c.capital], ["Head of state", c.headOfState], ["Government", c.government], ["Status", c.status]];
  return <div className="factbox">
    <div className="factbox-title">{d?.factTitle ?? d?.title ?? c.name}</div>
    <dl>{facts.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}
      {d?.anthem?.fact === k && <>
        <audio className="anthem" controls preload="none" aria-label={v}><source src={src(d.anthem.src)} /></audio>
        {d.anthem.credit && <small className="credit">{d.anthem.credit}</small>}
      </>}
    </dd></div>)}</dl>
  </div>;
}

function MapNote({ c }: { c: Country }) {
  const g = MAP_GROUPS.find(m => m.id === c.id);
  if (!g) return null;
  return <section className="article-section"><h2>On the 1936 map</h2>
    <p><span className="swatch" style={{ background: g.color }} /> {g.regions.length} mapped regions: {g.regions.join(", ")}.</p>
    <p><a className="textlink" href={`#atlas`}>Open the world atlas →</a></p>
  </section>;
}

export default function NationPage({ id, section }: { id: string; section?: string }) {
  const c = byId(id);
  const [d, setD] = useState<Dossier | undefined | null>(c?.dossier ? undefined : null);
  useEffect(() => { if (c?.dossier) loadDossier(id).then(x => setD(x ?? null)); }, [id, c?.dossier]);
  useEffect(() => {
    if (section && d) requestAnimationFrame(() => document.getElementById(section)?.scrollIntoView());
  }, [section, d]);

  if (!c) return <div className="page-head"><h1>Entry not found</h1><p><a className="textlink" href="#nations">Back to the register →</a></p></div>;
  if (d === undefined) return <p className="loading">Opening the archive…</p>;

  const crumbs = <div className="breadcrumb"><a href="#home">Encyclopaedia</a> / <a href="#nations">Nations</a> / {c.name}</div>;
  if (!d || d.short) {
    return <>
      {crumbs}
      <div className="page-head"><span className="eyebrow">{c.region} · 1 January 1936</span><h1>{c.name}</h1>{d?.intro && <p>{d.intro}</p>}</div>
      <div className="article-layout">
        <article className="article-body">
          {d?.sections.map(s => <section key={s.id} id={s.id} className="article-section"><h2>{s.title}</h2>{s.blocks.map((b, i) => <BlockView key={i} b={b} />)}</section>)}
          {!d && <p className="intro">{c.name} enters 1936 as a {c.status.toLocaleLowerCase()}, governed from {c.capital}.</p>}
          <MapNote c={c} />
          <p><a className="textlink" href="#nations">← Back to the register</a></p>
        </article>
        <aside className="sidebar"><Facts c={c} /></aside>
      </div>
    </>;
  }

  const toc = d.sections.map((s, i) => <a key={s.id} href={`#nation-${id}/${s.id}`}><small>{String(i + 1).padStart(2, "0")}</small>{s.title}</a>);
  return <>
    {crumbs}
    <div className="masthead">
      <div>
        <span className="eyebrow">{d.eyebrow}</span>
        <h1>{d.title}</h1>
        {d.native?.map(n => <p key={n.text} className="native" lang={n.lang}>{n.text}</p>)}
        {d.motto && <p className="motto">{d.motto}</p>}
      </div>
      {d.flag && <figure><img src={src(d.flag.src)} alt={d.flag.alt} /><figcaption>{d.flag.caption}</figcaption></figure>}
    </div>
    <div className="article-layout">
      <article className="article-body">
        {d.intro && <p className="intro">{d.intro}</p>}
        {d.opening && <div className="opening">{d.opening.map(o => <div key={o.name}><img src={src(o.src)} alt={o.name} /><span>{o.name}<small>{o.role}</small></span></div>)}</div>}
        <details className="mobile-toc"><summary>In this article · {d.sections.length} sections</summary>{toc}</details>
        {d.sections.map((s, i) => <section key={s.id} id={s.id} className="article-section">
          <span className="section-number">{String(i + 1).padStart(2, "0")}</span>
          <h2>{s.title}</h2>
          {s.blocks.map((b, j) => <BlockView key={j} b={b} />)}
        </section>)}
        <section className="article-section"><h2>Continue exploring</h2>
          <div className="actions"><a className="textlink" href="#atlas">Open the world atlas ↗</a><a className="textlink" href="#nations">Back to the register →</a></div>
        </section>
      </article>
      <aside className="sidebar">
        <Facts c={c} d={d} />
        <nav className="toc" aria-label="Article contents"><span className="eyebrow">In this article</span>{toc}</nav>
      </aside>
    </div>
  </>;
}
