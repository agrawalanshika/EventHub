import { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  CalendarDays,
  ChevronDown,
  Download,
  MapPin,
  MessageSquare,
  RefreshCw,
  Ticket,
  UserCheck,
  UsersRound,
} from "lucide-react";
import { Context, api, message, pretty, when } from "./lib";
import { Empty, Heading } from "./ui";

type Day = { date: string; made: number; active: number };
type Row = {
  id: string;
  title: string;
  category: string;
  venue: string;
  date: string;
  time: string;
  timezone: string;
  state: "upcoming" | "completed" | "cancelled";
  capacity: number;
  registered: number;
};
type Overview = {
  generated_at: string;
  days: number;
  totals: {
    users: number;
    active_users: number;
    admins: number;
    venues: number;
    upcoming_events: number;
    completed_events: number;
    cancelled_events: number;
    confirmed: number;
    cancelled: number;
    event_cancelled: number;
    upcoming_capacity: number;
    upcoming_booked: number;
    bookmarks: number;
  };
  registrations_by_day: Day[];
  events: Row[];
  categories: { category: string; events: number; registrations: number }[];
  venues: {
    name: string;
    location: string;
    capacity: number;
    upcoming_events: number;
    registrations: number;
  }[];
  recent_registrations: {
    registered_at: string;
    status: string;
    name: string;
    email: string;
    event_id: string;
    event: string;
  }[];
  assistant: {
    chats: number;
    messages: number;
    failed: number;
    avg_latency_ms: number;
    intents: { intent: string; count: number }[];
  };
};
type Person = {
  name: string;
  email: string;
  status: string;
  registered_at: string;
};

const ranges = [7, 30, 90];
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
const pct = (a: number, b: number) => (b ? Math.round((a / b) * 100) : 0);
const share = (a: number, b: number) =>
  a > 0 && pct(a, b) === 0 ? "<1%" : pct(a, b) + "%";
const num = (n: number) => n.toLocaleString("en-IN");
const short = (iso: string) =>
  new Date(iso + "T00:00:00").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
  });
const label: Record<string, string> = {
  CONFIRMED: "Confirmed",
  CANCELLED: "Cancelled",
  EVENT_CANCELLED: "Event cancelled",
};
// A spreadsheet treats a leading = + - @ as a formula, so neutralise it.
const cell = (v: string | number) => {
  const t = String(v);
  return '"' + (/^[=+\-@\t\r]/.test(t) ? "'" + t : t).replace(/"/g, '""') + '"';
};
function download(name: string, rows: (string | number)[][]) {
  const blob = new Blob(
    ["\ufeff" + rows.map((r) => r.map(cell).join(",")).join("\r\n")],
    {
      type: "text/csv;charset=utf-8",
    },
  );
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  URL.revokeObjectURL(a.href);
}

function Tile({
  icon: Icon,
  name,
  value,
  note,
  alert,
}: {
  icon: typeof Ticket;
  name: string;
  value: string;
  note?: string;
  alert?: boolean;
}) {
  return (
    <div className="stat ov-tile">
      <Icon aria-hidden />
      <span>{name}</span>
      <b className={alert ? "ov-alert" : ""}>{value}</b>
      {note && <small>{note}</small>}
    </div>
  );
}

function Meter({ value, max }: { value: number; max: number }) {
  const p = Math.min(100, pct(value, max));
  return (
    <div
      className="ov-meter"
      role="meter"
      aria-valuemin={0}
      aria-valuemax={max}
      aria-valuenow={value}
      aria-label={`${value} of ${max} seats booked`}
    >
      <i style={{ width: p + "%" }} className={p >= 90 ? "full" : ""} />
    </div>
  );
}

function Ranked({
  rows,
  unit,
}: {
  rows: { name: string; value: number; note?: string }[];
  unit: string;
}) {
  const top = Math.max(1, ...rows.map((r) => r.value));
  return (
    <ul className="ov-ranked">
      {rows.map((r) => (
        <li key={r.name} title={`${r.name}: ${r.value} ${unit}`}>
          <span>{r.name}</span>
          <div className="ov-track">
            <i style={{ width: (r.value / top) * 100 + "%" }} />
          </div>
          <b>{num(r.value)}</b>
          {r.note && <small>{r.note}</small>}
        </li>
      ))}
    </ul>
  );
}

function Columns({ days }: { days: Day[] }) {
  const [hover, setHover] = useState<number | null>(null),
    [table, setTable] = useState(false);
  const peak = Math.max(1, ...days.map((d) => d.made)),
    total = days.reduce((n, d) => n + d.made, 0);
  const busiest = days.reduce((a, d) => (d.made > a.made ? d : a), days[0]);
  const ticks = [days[0], days[Math.floor(days.length / 2)], days.at(-1)!];
  const at = hover === null ? null : days[hover];
  return (
    <div>
      <div className="ov-head">
        <p>
          <b>{num(total)}</b> registrations made
          {total > 0 && (
            <>
              {" "}
              · busiest day {short(busiest.date)} ({busiest.made})
            </>
          )}
        </p>
        <button className="chip" onClick={() => setTable(!table)}>
          {table ? "Show chart" : "Show table"}
        </button>
      </div>
      {table ? (
        <div className="ov-scroll">
          <table className="ov-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Made</th>
                <th>Still active</th>
              </tr>
            </thead>
            <tbody>
              {[...days].reverse().map((d) => (
                <tr key={d.date}>
                  <td>{short(d.date)}</td>
                  <td>{d.made}</td>
                  <td>{d.active}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div
          className="ov-chart"
          role="img"
          aria-label={`Registrations made per day, ${days.length} days, ${total} in total, peak ${peak}`}
          onPointerLeave={() => setHover(null)}
        >
          <div className="ov-grid" aria-hidden>
            <span>{peak}</span>
            <span>{Math.round(peak / 2)}</span>
            <span>0</span>
          </div>
          <div className="ov-cols">
            {days.map((d, i) => (
              <div
                key={d.date}
                className={"ov-col" + (hover === i ? " on" : "")}
                tabIndex={0}
                aria-label={`${short(d.date)}: ${d.made} made, ${d.active} still active`}
                onPointerEnter={() => setHover(i)}
                onFocus={() => setHover(i)}
                onBlur={() => setHover(null)}
              >
                <i style={{ height: (d.made / peak) * 100 + "%" }} />
              </div>
            ))}
            {at && hover !== null && (
              <div
                className="ov-tip"
                style={{
                  left: ((hover + 0.5) / days.length) * 100 + "%",
                  transform: `translateX(${
                    hover / days.length < 0.12
                      ? "-10%"
                      : hover / days.length > 0.88
                        ? "-90%"
                        : "-50%"
                  })`,
                }}
              >
                <b>{at.made}</b> made
                <small>
                  {short(at.date)} · {at.active} still active
                </small>
              </div>
            )}
          </div>
          <div className="ov-ticks" aria-hidden>
            {ticks.map((d) => (
              <span key={d.date}>{short(d.date)}</span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function Attendees({ id }: { id: string }) {
  const [people, set] = useState<Person[]>(),
    [err, fail] = useState("");
  useEffect(() => {
    api<Person[]>(`/admin/events/${id}/attendees`)
      .then(set)
      .catch((e) => fail(message(e)));
  }, [id]);
  if (err) return <p role="alert">{err}</p>;
  if (!people) return <p role="status">Loading attendees…</p>;
  if (!people.length) return <Empty>No one has registered yet.</Empty>;
  return (
    <div className="ov-scroll">
      <table className="ov-table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Status</th>
            <th>Registered</th>
          </tr>
        </thead>
        <tbody>
          {people.map((p, i) => (
            <tr key={p.email + i}>
              <td>{p.name}</td>
              <td>{p.email}</td>
              <td>{label[p.status] ?? p.status}</td>
              <td>{when(p.registered_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function AdminOverview(_: Context) {
  const [days, setDays] = useState(30),
    [data, setData] = useState<Overview>(),
    [err, fail] = useState(""),
    [loading, setLoading] = useState(false),
    [tab, setTab] = useState<"all" | Row["state"]>("upcoming"),
    [q, setQ] = useState(""),
    [all, showAll] = useState(false),
    [open, setOpen] = useState("");
  const loadData = useCallback(async () => {
    setLoading(true);
    fail("");
    try {
      setData(await api<Overview>("/admin/overview?days=" + days));
    } catch (e) {
      fail(message(e));
    } finally {
      setLoading(false);
    }
  }, [days]);
  useEffect(() => {
    loadData();
  }, [loadData]);

  if (!data)
    return (
      <section className="page">
        <Heading over="Admin workspace" title="Overview" />
        {err ? (
          <div role="alert">
            {err}{" "}
            <button className="chip" onClick={loadData}>
              Retry
            </button>
          </div>
        ) : (
          <p role="status">Loading overview…</p>
        )}
      </section>
    );

  const t = data.totals,
    a = data.assistant,
    visible = data.events.filter(
      (e) =>
        (tab === "all" || e.state === tab) &&
        [e.title, e.venue, e.category]
          .join(" ")
          .toLowerCase()
          .includes(q.toLowerCase()),
    ),
    mostBooked = data.events
      .filter((e) => e.state === "upcoming")
      .sort((x, y) => y.registered / y.capacity - x.registered / x.capacity)
      .slice(0, 6),
    failRate = pct(a.failed, a.messages);
  const counts = {
    all: data.events.length,
    upcoming: data.events.filter((e) => e.state === "upcoming").length,
    completed: data.events.filter((e) => e.state === "completed").length,
    cancelled: data.events.filter((e) => e.state === "cancelled").length,
  };
  return (
    <section className="page ov">
      <Heading over="Admin workspace" title="Overview">
        <button className="chip" onClick={loadData} disabled={loading}>
          <RefreshCw aria-hidden /> Refresh
        </button>
      </Heading>
      <div className="ov-filters">
        <div role="group" aria-label="Time range">
          {ranges.map((n) => (
            <button
              key={n}
              className={"chip" + (n === days ? " on" : "")}
              aria-pressed={n === days}
              onClick={() => setDays(n)}
            >
              Last {n} days
            </button>
          ))}
        </div>
        <small>Updated {when(data.generated_at)}</small>
      </div>
      {err && (
        <p role="alert">
          {err}{" "}
          <button className="chip" onClick={loadData}>
            Retry
          </button>
        </p>
      )}
      <div className={loading ? "ov-body loading" : "ov-body"}>
        <div className="grid ov-tiles">
          <Tile
            icon={Ticket}
            name="Active registrations"
            value={num(t.confirmed)}
            note={`${num(t.cancelled + t.event_cancelled)} cancelled`}
          />
          <Tile
            icon={CalendarDays}
            name="Upcoming events"
            value={num(t.upcoming_events)}
            note={`${t.completed_events} completed · ${t.cancelled_events} cancelled`}
          />
          <Tile
            icon={UserCheck}
            name="Seats booked"
            value={share(t.upcoming_booked, t.upcoming_capacity)}
            note={`${num(t.upcoming_booked)} of ${num(t.upcoming_capacity)} upcoming seats`}
          />
          <Tile
            icon={UsersRound}
            name="Users"
            value={num(t.users)}
            note={`${t.active_users} active · ${t.admins} admin${t.admins === 1 ? "" : "s"}`}
          />
          <Tile
            icon={MapPin}
            name="Venues"
            value={num(t.venues)}
            note={`${num(t.bookmarks)} saved events`}
          />
          <Tile
            icon={MessageSquare}
            name={`AI messages (${data.days}d)`}
            value={num(a.messages)}
            note={`${num(a.chats)} chats · ${num(a.avg_latency_ms)} ms avg`}
          />
        </div>

        <div className="split ov-split">
          <div className="panel">
            <h3>Registrations over time</h3>
            <Columns days={data.registrations_by_day} />
          </div>
          <div className="panel">
            <h3>Fullest upcoming events</h3>
            {!mostBooked.length && <Empty>No upcoming events.</Empty>}
            <ul className="ov-meters">
              {mostBooked.map((e) => (
                <li key={e.id}>
                  <div>
                    <a href={"/events/" + e.id}>{e.title}</a>
                    <small>{short(e.date)}</small>
                  </div>
                  <Meter value={e.registered} max={e.capacity} />
                  <b>
                    {e.registered}/{e.capacity}
                    <small> {pct(e.registered, e.capacity)}%</small>
                  </b>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="split ov-split even">
          <div className="panel">
            <h3>Registrations by category</h3>
            {!data.categories.length && <Empty>No data yet.</Empty>}
            <Ranked
              unit="registrations"
              rows={data.categories.map((r) => ({
                name: r.category,
                value: r.registrations,
                note: `${r.events} event${r.events === 1 ? "" : "s"}`,
              }))}
            />
          </div>
          <div className="panel">
            <h3>What people ask the assistant</h3>
            {!a.intents.length && <Empty>No messages in this period.</Empty>}
            <Ranked
              unit="messages"
              rows={a.intents.map((r) => ({
                name: cap(pretty(r.intent)),
                value: r.count,
              }))}
            />
            <p className={"ov-health" + (a.failed ? " bad" : "")}>
              {a.failed ? <AlertTriangle aria-hidden /> : null}
              {a.failed
                ? `${a.failed} failed (${failRate}% of messages)`
                : "No failed messages"}
            </p>
          </div>
        </div>

        <div className="panel ov-wide">
          <div className="ov-head">
            <h3>Events and attendance</h3>
            <button
              className="chip"
              onClick={() =>
                download("events.csv", [
                  [
                    "Title",
                    "Category",
                    "Venue",
                    "Date",
                    "Time",
                    "State",
                    "Capacity",
                    "Registered",
                  ],
                  ...visible.map((e) => [
                    e.title,
                    e.category,
                    e.venue,
                    e.date,
                    e.time,
                    e.state,
                    e.capacity,
                    e.registered,
                  ]),
                ])
              }
            >
              <Download aria-hidden /> Export CSV
            </button>
          </div>
          <div className="ov-filters">
            <div role="group" aria-label="Event state">
              {(["upcoming", "completed", "cancelled", "all"] as const).map(
                (s) => (
                  <button
                    key={s}
                    className={"chip" + (tab === s ? " on" : "")}
                    aria-pressed={tab === s}
                    onClick={() => setTab(s)}
                  >
                    {cap(s)} · {counts[s]}
                  </button>
                ),
              )}
            </div>
            <input
              aria-label="Find events"
              placeholder="Find by title, venue or category"
              value={q}
              onChange={(e) => setQ(e.target.value)}
            />
          </div>
          {!visible.length && <Empty>No events match.</Empty>}
          <ul className="ov-events">
            {(all ? visible : visible.slice(0, 10)).map((e) => (
              <li key={e.id} className={open === e.id ? "open" : ""}>
                <div className="ov-event">
                  <div>
                    <a href={"/events/" + e.id}>
                      <strong>{e.title}</strong>
                    </a>
                    <small>
                      {e.category} · {e.venue} · {short(e.date)}, {e.time}
                    </small>
                  </div>
                  <span className={"ov-state " + e.state}>{cap(e.state)}</span>
                  <Meter value={e.registered} max={e.capacity} />
                  <b>
                    {e.registered}/{e.capacity}
                  </b>
                  <button
                    className="chip"
                    aria-expanded={open === e.id}
                    onClick={() => setOpen(open === e.id ? "" : e.id)}
                  >
                    Attendees <ChevronDown aria-hidden />
                  </button>
                </div>
                {open === e.id && <Attendees id={e.id} />}
              </li>
            ))}
          </ul>
          {visible.length > 10 && (
            <button className="chip ov-more" onClick={() => showAll(!all)}>
              {all ? "Show fewer" : `Show all ${visible.length} events`}
            </button>
          )}
        </div>

        <div className="split ov-split even">
          <div className="panel">
            <h3>Latest registrations</h3>
            {!data.recent_registrations.length && <Empty>None yet.</Empty>}
            <ul className="ov-feed">
              {data.recent_registrations.map((r, i) => (
                <li key={i}>
                  <div>
                    <strong>{r.name}</strong>
                    <small>{r.email}</small>
                  </div>
                  <div>
                    <a href={"/events/" + r.event_id}>{r.event}</a>
                    <small>
                      {label[r.status] ?? r.status} · {when(r.registered_at)}
                    </small>
                  </div>
                </li>
              ))}
            </ul>
          </div>
          <div className="panel">
            <h3>Venues</h3>
            {!data.venues.length && <Empty>No active venues.</Empty>}
            <ul className="ov-feed">
              {data.venues.map((v) => (
                <li key={v.name}>
                  <div>
                    <strong>{v.name}</strong>
                    <small>
                      {v.location} · seats {v.capacity}
                    </small>
                  </div>
                  <div>
                    {v.upcoming_events} upcoming
                    <small>{num(v.registrations)} registrations</small>
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
}
