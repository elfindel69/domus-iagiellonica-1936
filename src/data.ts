import registerJson from "./data/register.json";
import timelineJson from "./data/timeline.json";
import mapJson from "./data/map-1936.json";

export type Country = {
  id: string; name: string; capital: string; headOfState: string; government: string;
  status: string; region: string; searchTerms: string[]; dossier: boolean;
};
export type Block =
  | { t: "p"; text: string }
  | { t: "h"; text: string }
  | { t: "caption"; text: string }
  | { t: "note"; text: string }
  | { t: "table"; rows: string[][] }
  | { t: "figure"; src: string; alt: string; caption: string }
  | { t: "profile"; portrait: string | null; flag: string | null; flagAlt: string | null; eyebrow: string; name: string; lines: string[] };
export type Section = { id: string; title: string; blocks: Block[] };
export type Dossier = {
  short?: boolean; eyebrow?: string; title?: string; factTitle?: string;
  native?: { text: string; lang: string }[]; motto?: string;
  flag?: { src: string; alt: string; caption: string };
  opening?: { src: string; name: string; role: string }[];
  facts?: [string, string][]; anthem?: { fact: string; src: string; credit?: string };
  intro?: string | null; sections: Section[];
};
export type MapGroup = { color: string; label: string; id: string | null; regions: string[] };
export type Event = { date: string; title: string; text: string };

export const COUNTRIES = registerJson as Country[];
export const TIMELINE = timelineJson as Event[];
export const MAP_GROUPS = mapJson as MapGroup[];
export const REGIONS = ["Europe", "Africa", "Middle East", "Asia & Pacific", "Americas"];
export const byId = (id: string) => COUNTRIES.find(c => c.id === id);

const loaders = import.meta.glob<{ default: Dossier }>("./data/dossiers/*.json");
export const loadDossier = async (id: string) => {
  const l = loaders[`./data/dossiers/${id}.json`];
  return l ? (await l()).default : undefined;
};

export const matches = (c: Country, q: string) =>
  [c.name, c.capital, c.headOfState, c.government, c.status, ...c.searchTerms]
    .some(v => v.toLocaleLowerCase().includes(q.toLocaleLowerCase()));

export const asset = (p: string) => `./${p}`;
