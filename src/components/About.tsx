import { COUNTRIES } from "../data";
import { PageHead } from "./Chrome";

export default function About() {
  return <div className="prose">
    <PageHead kicker="The editorial archive" title="About this encyclopaedia" />
    <p><i>Domus Iagiellonica</i> is an alternate history in which Sigismund II’s heir survives in 1549 and the Jagiellonian dynasty rules a hereditary Polish–Lithuanian Commonwealth into the modern age. This site describes the world at the start of the Hearts of Iron IV mod, on <strong>1 January 1936</strong>.</p>
    <h2>What is here</h2>
    <ul>
      <li>A register of {COUNTRIES.length} states and administrations, with their capitals, heads of state and governments.</li>
      <li>Illustrated dossiers for the major powers, with the political paths open to each nation during the campaign.</li>
      <li>An interactive political map of 1936 and a chronology from 1549 to the opening date.</li>
    </ul>
    <h2>Canon</h2>
    <p>The content follows the DOI canon as revised in December 2026: the 1936 leader register, the 1936 map, and the general timeline. Political alternatives describe campaign possibilities after the opening date; they are not part of the starting situation.</p>
    <p>Portraits are artistic reconstructions for 1936, and the flags illustrate the mod’s political paths.</p>
    <h2>The wider world</h2>
    <p>For the full history from 1549 to 2026, see the <a className="textlink" href="https://elfindel69.github.io/domus-iagiellonica-pwa/">Domus Iagiellonica interactive timeline ↗</a>.</p>
  </div>;
}
