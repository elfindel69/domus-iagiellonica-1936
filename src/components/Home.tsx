import { COUNTRIES } from "../data";

const FEATURED = [
  ["poland-lithuania", "The Commonwealth", "The Jagiellonian crown survives. From Warsaw to its colonies in East Africa, the Commonwealth enters 1936 as a great power under Jan V."],
  ["germany", "The German Empire", "Kaiser Wilhelm III reigns, Hugenberg governs, and Röhm’s DAP and its SA challenge the state from the street."],
  ["russia", "The Russian Empire", "Restored after the White victory of 1925, the constitutional empire of Michael II looks for its place among the powers."],
  ["federal-kingdom-of-america", "The Federal Kingdom", "A crowned federation since 1789: King John I reigns while Roosevelt’s New Deal tests the federal bargain."],
  ["france", "The Kingdom of France", "The Orléans monarchy, restored in 1871, faces the political storms of the 1930s under Jean III."],
  ["italy", "The Italian Empire", "Mussolini’s regime claims the Napoleonic legacy and prepares for war in Ethiopia."],
];
const OTHERS = ["united-kingdom", "ukraine", "united-baltic-duchy", "china", "kenya", "madagascar", "liberia"];

export default function Home() {
  const name = (id: string) => COUNTRIES.find(c => c.id === id)?.name ?? id;
  return <>
    <section className="hero">
      <div>
        <span className="eyebrow">The world on 1 January 1936</span>
        <h1>A different inheritance.<br /><em>A world reshaped.</em></h1>
        <p>One dynasty endures. Since 1549, five centuries of history have taken another course. Explore the nations, rulers and fault lines of the <i>Domus Iagiellonica</i> world at the opening of the Hearts of Iron IV campaign.</p>
        <div className="actions">
          <a className="button" href="#nations">Explore the nations ↗</a>
          <a className="textlink" href="#chronology">Trace the history →</a>
        </div>
      </div>
      <a className="map-preview" href="#atlas" aria-label="Open the world atlas">
        <img src="./assets/world-1936.png" alt="Political map of the Domus Iagiellonica world in 1936" />
        <span className="map-stamp">1936</span>
        <div className="map-caption"><span>Plate I · The political world</span><span>Open the atlas ↗</span></div>
      </a>
    </section>
    <div className="stats">
      <div className="stat"><strong>1549</strong><span>The dynasty’s<br />turning point</span></div>
      <div className="stat"><strong>{COUNTRIES.length}</strong><span>States and<br />administrations</span></div>
      <div className="stat"><strong>{FEATURED.length + OTHERS.length}</strong><span>Illustrated<br />national dossiers</span></div>
      <div className="stat"><strong>1936</strong><span>The campaign<br />begins</span></div>
    </div>
    <section className="block">
      <div className="section-heading"><div><span className="eyebrow">From the encyclopaedia</span><h2>Powers of a changing world</h2></div><a className="textlink" href="#nations">All nations →</a></div>
      <div className="feature-grid">
        {FEATURED.map(([id, kicker, text], i) => <a key={id} className={`feature${i === 0 ? " primary" : ""}`} href={`#nation-${id}`}>
          <span className="number">{["I", "II", "III", "IV", "V", "VI"][i]}</span>
          <span className="eyebrow">{kicker}</span><h3>{name(id)}</h3><p>{text}</p><span className="arrow">Read the dossier →</span>
        </a>)}
      </div>
      <div className="chips"><span className="eyebrow">More dossiers</span>{OTHERS.map(id => <a key={id} href={`#nation-${id}`}>{name(id)}</a>)}</div>
    </section>
  </>;
}
