import { useState } from "react";
import { TIMELINE } from "../data";
import { PageHead } from "./Chrome";

const ERAS: [string, string, (y: number) => boolean][] = [
  ["all", "All periods · 1549–1936", () => true],
  ["early", "Dynasty & early modern world · before 1789", y => y < 1789],
  ["modern", "Revolutions & restorations · 1789–1913", y => y >= 1789 && y < 1914],
  ["war", "Great War & interwar years · 1914–1936", y => y >= 1914],
];

export default function Chronology() {
  const [era, setEra] = useState("all");
  const test = ERAS.find(e => e[0] === era)![2];
  const list = TIMELINE.filter(t => test(Number(t.date.match(/\d{4}/)![0])));
  return <>
    <PageHead kicker="Five centuries of change" title="The road to 1936">
      From the birth of the Jagiellonian heir to the opening of the campaign, following the canonical DOI timeline.
    </PageHead>
    <div className="filters">
      {ERAS.map(([k, l]) => <button key={k} className={`pill${era === k ? " active" : ""}`} onClick={() => setEra(k)}>{l}</button>)}
    </div>
    <ol className="timeline">
      {list.map(t => <li key={t.date + t.title}><time>{t.date}</time><div><h3>{t.title}</h3><p>{t.text}</p></div></li>)}
    </ol>
  </>;
}
