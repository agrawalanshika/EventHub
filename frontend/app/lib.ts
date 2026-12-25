export type User = {
  id: string;
  name: string;
  email: string;
  role: "USER" | "ADMIN";
  active: boolean;
};
export type Venue = {
  id: string;
  name: string;
  location: string;
  capacity: number;
  active: boolean;
};
export type EventItem = {
  id: string;
  title: string;
  description: string;
  category: string;
  venue_id: string;
  venue_name?: string;
  city?: string;
  date: string;
  time: string;
  starts_at: string;
  ends_at: string;
  timezone: string;
  status: string;
  remaining: number;
  capacity: number;
};
export type Registration = {
  id: string;
  user_id: string;
  event_id: string;
  registered_at: string;
  status: string;
};
export type Stats = { events: number; registrations: number };
export type Citation = { filename: string; page: number };
export type Run = {
  id: string;
  user_id: string;
  intent: string;
  status: string;
  latency_ms: number;
  error: string | null;
  request_id: string;
  started_at: string;
  user_name?: string;
  preview?: string;
  tool_names?: string[];
};
export type Data = {
  events: EventItem[];
  venues: Venue[];
  bookmarks: string[];
  registrations: Registration[];
  users: User[];
  stats: Stats;
  runs: Run[];
  roster: Registration[];
};
export type Props = { user: User | null; page: string; id?: string };
export type Context = Props &
  Data & {
    refresh: () => Promise<void>;
    notify: (s: string) => void;
    admin: boolean;
  };
export const categories = [
  "Music",
  "Tech",
  "Workshops",
  "Design",
  "Sports",
  "Other",
];
export const cityOf = (location?: string) =>
  location?.split(",").at(-1)?.trim() || "";
const eventCovers = new Map<string, string>(
  Object.entries({
    "Future of AI Summit": "/events/future-of-ai-summit.jpg",
    "Afterglow Sessions": "/events/afterglow-sessions.jpg",
    "AI Workshop": "/events/ai-workshop.jpg",
    "Aurora Live": "/events/aurora-live.jpg",
    "Design Assembly": "/events/design-assembly.jpg",
    "Stadium Nights": "/events/stadium-nights.jpg",
    "Golden Hour Fest": "/events/golden-hour-fest.jpg",
    "Yamuna Acoustic Evening": "/events/yamuna-acoustic-evening.jpg",
    "Type Walk Delhi": "/events/type-walk-delhi.jpg",
    "Cloud Builders Meetup": "/events/cloud-builders-meetup.jpg",
    "Clay on the Wheel": "/events/clay-on-the-wheel.jpg",
    "Aravali Football Cup": "/events/aravali-football-cup.jpg",
    "Bandra Indie Nights": "/events/bandra-indie-nights.jpg",
    "Street Photography Lab": "/events/street-photography-lab.jpg",
    "Pune Open Source Day": "/events/pune-open-source-day.jpg",
    "Deccan Product Forum": "/events/deccan-product-forum.jpg",
    "Courtyard Ragas": "/events/courtyard-ragas.jpg",
    "Kolkata Print Fair": "/events/kolkata-print-fair.jpg",
    "Jaipur Block Printing": "/events/jaipur-block-printing.jpg",
    "Sabarmati Cricket Classic": "/events/sabarmati-cricket-classic.jpg",
    "Kochi Sketch Club": "/events/kochi-sketch-club.jpg",
    "Delhi Jazz Exchange": "/events/delhi-jazz-exchange.jpg",
    "Mumbai Design Crit": "/events/mumbai-design-crit.jpg",
    "NCR Robotics Lab": "/events/ncr-robotics-lab.jpg",
    "Pune Data Stories": "/events/pune-data-stories.jpg",
    "Jaipur Textile Circle": "/events/jaipur-textile-circle.jpg",
    "Monsoon Strings": "/events/monsoon-strings.jpg",
    "Sabarmati Football Finals": "/events/sabarmati-football-finals.jpg",
    "Kochi Zine Studio": "/events/kochi-zine-studio.jpg",
    "Hyderabad Mobile Meetup": "/events/hyderabad-mobile-meetup.jpg",
    "Kolkata Poster Exchange": "/events/kolkata-poster-exchange.jpg",
    "Bengaluru Rhythm Lab": "/events/bengaluru-rhythm-lab.jpg",
    "New Year Day Concert": "/events/new-year-day-concert.svg",
    "Intro to Prompt Engineering": "/events/intro-to-prompt-engineering.svg",
    "Winter Street Football League":
      "/events/winter-street-football-league.svg",
    "Delhi Christmas Carnival": "/events/delhi-christmas-carnival.svg",
    "New Year's Eve Overnight Bash": "/events/new-years-eve-overnight-bash.svg",
  }),
);
export function picture(e: EventItem) {
  const cover = eventCovers.get(e.title);
  if (cover) return cover;
  // Each custom event gets an abstract poster derived from its UUID.
  const key = e.id.replace(/[^a-f0-9]/gi, "").padEnd(32, "0");
  const hue = parseInt(key.slice(0, 6), 16) % 360;
  const rings = Array.from({ length: 8 }, (_, i) => {
    const pos = parseInt(key.slice(i * 4, i * 4 + 4), 16);
    return `<circle cx="${pos % 800}" cy="${Math.floor(pos / 800) * 6}" r="${85 + i * 20}" fill="none" stroke="hsl(${(hue + i * 9) % 360},90%,65%)" stroke-width="15" opacity=".55"/>`;
  }).join("");
  return (
    "data:image/svg+xml," +
    encodeURIComponent(
      `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 500"><rect width="800" height="500" fill="#03221d"/>${rings}</svg>`,
    )
  );
}
export const pretty = (s: string) => s.replaceAll("_", " ").toLowerCase();
export const upcoming = (e: EventItem) =>
  e.status === "SCHEDULED" && Date.parse(e.starts_at) > Date.now();
export const fmt = (e: EventItem, opts: Intl.DateTimeFormatOptions) =>
  new Date(e.starts_at).toLocaleString("en-GB", {
    timeZone: e.timezone,
    ...opts,
  });
export const day = (e: EventItem) => fmt(e, { day: "2-digit", month: "short" });
export const time = (e: EventItem) =>
  fmt(e, { hour: "numeric", minute: "2-digit", hour12: true }).toUpperCase();
export const when = (s: string) =>
  new Date(s).toLocaleString("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
  });
export const message = (e: unknown) =>
  e instanceof Error ? e.message : "Please try again.";
export class ApiError extends Error {
  constructor(
    public data: { message: string; session_id?: string; run_id?: string },
    public status: number,
  ) {
    super(data.message);
  }
}
export async function api<T = unknown>(
  path: string,
  method = "GET",
  body?: object,
  requestId?: string,
): Promise<T> {
  const res = await fetch("/api" + path, {
    method,
    cache: "no-store",
    headers: {
      "X-EventHub": "web",
      "Content-Type": "application/json",
      ...(requestId ? { "X-Request-ID": requestId } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json();
  if (!res.ok) {
    if (res.status === 401 && path !== "/auth/login") location.assign("/login");
    throw new ApiError(data, res.status);
  }
  return data;
}
export const empty: Data = {
  events: [],
  venues: [],
  bookmarks: [],
  registrations: [],
  users: [],
  runs: [],
  roster: [],
  stats: { events: 0, registrations: 0 },
};
export async function load({ page, id, user }: Props): Promise<Data> {
  if (!user)
    return page === "home"
      ? { ...empty, events: await api<EventItem[]>("/discover") }
      : empty;
  const admin = user.role === "ADMIN";
  const [events, venues, bookmarks, registrations, stats, users, runs, roster] =
    await Promise.all([
      api<EventItem[]>("/events"),
      api<Venue[]>("/venues"),
      api<string[]>("/bookmarks"),
      api<Registration[]>("/registrations/me"),
      api<Stats>("/stats"),
      admin && (id || page === "admin/users") ? api<User[]>("/users") : [],
      admin && (page === "dashboard" || page === "admin/agent-activity")
        ? api<Run[]>("/agent-runs")
        : [],
      admin && id
        ? api<Registration[]>("/events/" + id + "/registrations")
        : [],
    ]);
  return {
    events: events.map((e) => ({
      ...e,
      city: cityOf(venues.find((v) => v.id === e.venue_id)?.location),
      venue_name: venues.find((v) => v.id === e.venue_id)?.name,
    })),
    venues,
    bookmarks,
    registrations,
    stats,
    users,
    runs,
    roster,
  };
}
