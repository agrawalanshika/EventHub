import { useState, useRef } from "react";
import {
  ArrowRight,
  ArrowLeft,
  ArrowUpRight,
  Sparkles,
  Bookmark,
  Search,
  CalendarDays,
  Ticket,
  UsersRound,
  MapPin,
} from "lucide-react";
import {
  Context,
  EventItem,
  api,
  message,
  categories,
  cityOf,
  upcoming,
  picture,
  day,
  time,
  pretty,
  fmt,
  when,
} from "./lib";
import { Heading, LinkTo, Meta, Empty, Do } from "./ui";
import { EventEditor } from "./Manage";
function features(events: EventItem[]) {
  const order = ["Aurora Live", "Bandra Indie Nights", "Type Walk Delhi"];
  return events
    .filter(upcoming)
    .sort(
      (a, b) =>
        (order.includes(a.title) ? order.indexOf(a.title) : 10) -
        (order.includes(b.title) ? order.indexOf(b.title) : 10),
    )
    .slice(0, 3);
}
export function Hero({ events }: Context) {
  const [slide, set] = useState(0),
    scene = useRef<HTMLDivElement>(null);
  const list = features(events),
    index = slide % (list.length || 1),
    e = list[index];
  return (
    <div
      className={"hero " + (index ? "alt" : "")}
      onPointerMove={(ev) => {
        if (
          scene.current &&
          innerWidth > 800 &&
          !matchMedia("(prefers-reduced-motion:reduce)").matches
        )
          scene.current.style.transform =
            "scale(1.022) translate(" +
            (0.5 - ev.clientX / innerWidth) * 1.35 +
            "%," +
            (0.5 - ev.clientY / innerHeight) * 1.3 +
            "%)";
      }}
    >
      <div
        className="scene"
        ref={scene}
        key={index}
        style={{
          backgroundImage: "url(" + (index ? picture(e) : "/hero.png") + ")",
        }}
      />
      <div className="copy">
        <div className="eyebrow">
          <i />
          Across India
        </div>
        <h1>
          Find your next
          <br />
          <span className="mint">experience.</span>
        </h1>
        <p>
          From live music to hands-on workshops, discover
          <br className="wide" /> what’s happening around you.
        </p>
        <div className="ctas flex">
          <a className="btn" href="/events">
            Explore events <ArrowUpRight />
          </a>
          <a className="btn ghost" href="/ai-assistant">
            <Sparkles />
            Ask AI
          </a>
        </div>
      </div>
      {e && (
        <div className="herofoot">
          <div className="number flex">
            {list.length > 1 && (
              <>
                <button
                  className="circle"
                  aria-label="Previous feature"
                  onClick={() => set(index + list.length - 1)}
                >
                  <ArrowLeft />
                </button>
                <button
                  className="circle"
                  aria-label="Next feature"
                  onClick={() => set(index + 1)}
                >
                  <ArrowRight />
                </button>
                <span className="ml-4">0{index + 1}</span>
                <div className="progress">
                  {list.map((a, i) => (
                    <b key={a.id} className={i === index ? "lit" : ""} />
                  ))}
                </div>
                <span className="text-[#98aaa3]">0{list.length}</span>
              </>
            )}
          </div>
          <a
            className="featured flex"
            aria-live="polite"
            href={"/events/" + e.id}
          >
            <div>
              <div className="tiny">Featured event</div>
              <strong>
                {e.title} · {day(e)}
              </strong>
            </div>
            <div className="circle">
              <ArrowUpRight />
            </div>
          </a>
        </div>
      )}
    </div>
  );
}
function Card({ e, c }: { e: EventItem; c: Context }) {
  const [busy, set] = useState(false),
    saved = c.bookmarks.includes(e.id),
    url = "/events/" + e.id;
  async function save() {
    if (!c.user) {
      location.assign("/login?next=" + url);
      return;
    }
    set(true);
    try {
      await api("/bookmarks/" + e.id, saved ? "DELETE" : "PUT");
      await c.refresh();
      c.notify(saved ? "Removed from saved" : "Saved to your dashboard");
    } catch (err) {
      c.notify(message(err));
    } finally {
      set(false);
    }
  }
  return (
    <article className="card">
      <a href={url} className="photo">
        <img alt={e.title} src={picture(e)} />
        <div className="date">
          <b>{e.date.slice(-2)}</b>
          {fmt(e, { month: "short" })}
        </div>
      </a>
      <button
        className={"circle " + (saved ? "selected" : "")}
        aria-label={"Save " + e.title}
        aria-pressed={saved}
        disabled={busy}
        onClick={save}
      >
        <Bookmark fill={saved ? "currentColor" : "none"} />
      </button>
      <a href={url}>
        <div className="tiny">
          {e.category}
          {!upcoming(e)
            ? " · " + pretty(e.status)
            : !e.remaining
              ? " · Sold out"
              : ""}
        </div>
        <h3>{e.title}</h3>
      </a>
      <Meta e={e} />
    </article>
  );
}
export function Browser(c: Context) {
  const cities = [
    ...new Set(c.events.map((e) => e.city || "").filter(Boolean)),
  ].sort();
  const [city, setCity] = useState("");
  const matches = (name?: string) =>
    !city ||
    (city === "Delhi NCR"
      ? [
          "Delhi",
          "Gurugram",
          "Noida",
          "Faridabad",
          "Ghaziabad",
          "New Delhi",
        ].includes(name || "")
      : city === name);
  const [cat, choose] = useState("All"),
    [search, type] = useState(""),
    [date, pick] = useState(""),
    [venue, select] = useState(
      () => new URLSearchParams(location.search).get("venue") || "",
    ),
    [status, show] = useState("Upcoming");
  const list = c.events.filter(
    (e) =>
      (status === "All" ||
        (status === "Upcoming" ? upcoming(e) : e.status === status)) &&
      matches(e.city) &&
      (!venue || venue === e.venue_id) &&
      (!date || date === e.date) &&
      (cat === "All" || cat === e.category) &&
      [e.title, e.city, e.venue_name, e.description, e.category]
        .join(" ")
        .toLowerCase()
        .includes(search.trim().toLowerCase()),
  );
  return (
    <section className="page">
      <Heading
        title="Explore events"
        over={
          (city || "Across India") +
          " / " +
          list.length +
          (list.length === 1 ? " event" : " events")
        }
      >
        {c.admin ? (
          <EventEditor c={c} />
        ) : (
          <LinkTo href="/registrations">My registrations</LinkTo>
        )}
      </Heading>
      <div className="chips">
        {[
          "All",
          ...categories.filter(
            (cat) =>
              cat !== "Other" || c.events.some((e) => e.category === cat),
          ),
        ].map((v) => (
          <button
            key={v}
            className={"chip " + (cat === v ? "on" : "")}
            aria-pressed={cat === v}
            onClick={() => choose(v)}
          >
            {v}
          </button>
        ))}
        <label className="search flex">
          <Search />
          <input
            aria-label="Search events"
            placeholder="Search events"
            type="search"
            value={search}
            onChange={(e) => type(e.target.value)}
          />
        </label>
      </div>

      <div className="filters">
        <select
          aria-label="City"
          value={city}
          onChange={(e) => {
            setCity(e.target.value);
            select("");
          }}
        >
          <option value="">All cities</option>
          <option>Delhi NCR</option>
          {cities.map((v) => (
            <option key={v}>{v}</option>
          ))}
        </select>
        <select
          aria-label="Venue"
          value={venue}
          onChange={(e) => select(e.target.value)}
        >
          <option value="">All venues</option>
          {c.venues
            .filter((v) => matches(cityOf(v.location)))
            .map((v) => (
              <option key={v.id} value={v.id}>
                {v.name}
              </option>
            ))}
        </select>
        <input
          aria-label="Date"
          type="date"
          value={date}
          onChange={(e) => pick(e.target.value)}
        />
        <select
          aria-label="Status"
          value={status}
          onChange={(e) => show(e.target.value)}
        >
          {["Upcoming", "All", "COMPLETED", "CANCELLED"].map((v) => (
            <option key={v} value={v}>
              {pretty(v)}
            </option>
          ))}
        </select>
        <button
          className="mint"
          onClick={() => {
            setCity("");
            select("");
            pick("");
            type("");
            choose("All");
            show("Upcoming");
          }}
        >
          Reset
        </button>
      </div>
      <div className="grid">
        {list.length ? (
          list.map((e) => <Card key={e.id} e={e} c={c} />)
        ) : (
          <Empty>No events match these filters.</Empty>
        )}
      </div>
    </section>
  );
}
function Seat({ c, e }: { c: Context; e: EventItem }) {
  const joined = c.registrations.some(
    (r) => r.status === "CONFIRMED" && r.event_id === e.id,
  );
  return (
    <div className="panel">
      <h3>
        {joined
          ? "You’re registered"
          : !upcoming(e)
            ? pretty(e.status)
            : e.remaining
              ? "Reserve your spot"
              : "Sold out"}
      </h3>
      <div className="meta">
        <CalendarDays />
        {day(e)} {e.date.slice(0, 4)} · {time(e)} –{" "}
        {new Date(e.ends_at).toLocaleString("en-GB", {
          timeZone: e.timezone,
          hour: "numeric",
          minute: "2-digit",
          hour12: true,
        })}{" "}
        ({e.timezone})
      </div>
      <Meta e={e} />
      <p>
        {e.remaining} of {e.capacity} seats left
      </p>
      {upcoming(e) && (joined || e.remaining > 0) && (
        <Do
          style="btn"
          confirmText={
            joined ? "Cancel your registration for " + e.title + "?" : undefined
          }
          action={async () => {
            await api(
              "/events/" + e.id + "/register",
              joined ? "DELETE" : "POST",
            );
            await c.refresh();
            c.notify(
              joined ? "Registration cancelled" : "Registration confirmed",
            );
          }}
        >
          {joined ? "Cancel registration" : "Register for free"} <ArrowRight />
        </Do>
      )}
    </div>
  );
}
export function Detail(c: Context) {
  const e = c.events.find((a) => a.id === c.id);
  if (!e)
    return (
      <section className="page">
        <Empty>
          Event unavailable. <a href="/events">View events</a>
        </Empty>
      </section>
    );
  return (
    <section className="page">
      <LinkTo href="/events">All events</LinkTo>
      <div className="detail">
        <img className="fullimg" alt={e.title} src={picture(e)} />
      </div>
      <div className="split">
        <div>
          <Heading title={e.title} over={e.category} />
          <p>{e.description}</p>
          <p className="my-4">
            {c.venues.find((v) => v.id === e.venue_id)?.location}
          </p>
          <LinkTo href={"/ai-assistant?event=" + e.id}>
            Ask about this event
          </LinkTo>
          {c.admin && upcoming(e) && (
            <div className="chips">
              <EventEditor c={c} event={e} />
              <Do
                confirmText="Cancel this event and all confirmed seats?"
                action={async () => {
                  await api("/events/" + e.id, "DELETE");
                  await c.refresh();
                  c.notify("Event cancelled");
                }}
              >
                Cancel event
              </Do>
            </div>
          )}
        </div>
        <Seat c={c} e={e} />
      </div>
      {c.admin && (
        <div className="mt-10">
          <h3>Participant roster</h3>
          {c.roster.length ? (
            c.roster.map((r) => (
              <div className="row" key={r.id}>
                <div>
                  {c.users.find((u) => u.id === r.user_id)?.name}
                  <p>{when(r.registered_at)}</p>
                </div>
                <span>{pretty(r.status)}</span>
              </div>
            ))
          ) : (
            <Empty>No registrations yet.</Empty>
          )}
        </div>
      )}
    </section>
  );
}

function Row({ e, status }: { e: EventItem; status?: string }) {
  return (
    <a className="row" href={"/events/" + e.id}>
      <img alt="" src={picture(e)} />
      <div>
        <h3>{e.title}</h3>
        <p>
          {day(e)} · {time(e)} ·{" "}
          {[e.venue_name, e.city].filter(Boolean).join(", ")}
        </p>
        {status && <p className="mint">{status}</p>}
      </div>
      <ArrowUpRight />
    </a>
  );
}
function Rows({ list }: { list: EventItem[] }) {
  return list.length ? (
    list.map((e) => <Row key={e.id} e={e} />)
  ) : (
    <Empty>
      Nothing here yet.{" "}
      <a href="/events" className="mint">
        Explore events
      </a>
    </Empty>
  );
}
export function Passes(c: Context) {
  const [history, setHistory] = useState(false);
  const active = c.registrations.filter((r) => r.status === "CONFIRMED"),
    past = c.registrations.filter((r) => r.status !== "CONFIRMED");
  const shown = history ? [...active, ...past] : active;
  return (
    <section className="page">
      <Heading over="Your schedule" title="My registrations">
        <LinkTo href="/events">Explore events</LinkTo>
      </Heading>
      {!active.length && <Empty>No active registrations yet.</Empty>}
      {shown.map((r) => {
        const e = c.events.find((e) => e.id === r.event_id);
        return (
          e && (
            <Row
              key={r.id}
              e={e}
              status={
                r.status === "CONFIRMED"
                  ? "Confirmed"
                  : r.status === "EVENT_CANCELLED"
                    ? "Event was cancelled"
                    : "You cancelled this"
              }
            />
          )
        );
      })}
      {past.length > 0 && (
        <button
          className="chip mt-4"
          aria-pressed={history}
          onClick={() => setHistory(!history)}
        >
          {history ? "Hide" : "Show"} cancelled ({past.length})
        </button>
      )}
    </section>
  );
}
export function Dashboard(c: Context) {
  const feature = features(c.events)[0],
    list = c.events.filter((e) =>
      c.registrations.some(
        (r) => r.event_id === e.id && r.status === "CONFIRMED",
      ),
    );
  const stats = c.admin
    ? ([
        [c.stats.events, "Upcoming", CalendarDays],
        [c.venues.filter((v) => v.active).length, "Venues", MapPin],
        [c.stats.registrations, "Bookings", UsersRound],
      ] as const)
    : ([
        [c.stats.registrations, "Registered", Ticket],
        [c.bookmarks.length, "Saved", Bookmark],
        [c.stats.events, "Upcoming", CalendarDays],
      ] as const);
  return (
    <section className="page">
      <Heading
        title={
          c.admin ? "Event overview" : "Welcome, " + c.user?.name.split(" ")[0]
        }
        over={c.admin ? "Admin dashboard" : "Personal dashboard"}
      >
        {c.admin ? (
          <EventEditor c={c} />
        ) : (
          <LinkTo href="/registrations">My registrations</LinkTo>
        )}
      </Heading>
      <div className="grid stats">
        {stats.map(([n, label, Icon]) => (
          <div className="stat" key={label}>
            <Icon />
            <span>{label}</span>
            <b>{String(n).padStart(2, "0")}</b>
          </div>
        ))}
      </div>
      {feature && (
        <div
          className="banner"
          style={{ backgroundImage: "url(" + picture(feature) + ")" }}
        >
          <div className="eyebrow">Featured · {day(feature)}</div>
          <h2>{feature.title}</h2>
          <p>
            {feature.venue_name} · {feature.city}
          </p>
          <a className="btn small" href={"/events/" + feature.id}>
            View event <ArrowUpRight />
          </a>
        </div>
      )}
      {c.admin ? (
        <>
          <div className="chips">
            <LinkTo href="/admin/overview">Admin overview</LinkTo>
            <LinkTo href="/admin/users">User management</LinkTo>
            <LinkTo href="/admin/agent-activity">Agent activity</LinkTo>
            <LinkTo href="/venues">All venues</LinkTo>
          </div>
          <div className="split">
            <div>
              <h3>Manage events</h3>
              <Rows list={c.events.filter(upcoming)} />
            </div>
            <div>
              <h3>Latest activity</h3>
              {!c.runs.length && <Empty>No runs yet.</Empty>}
              {c.runs.slice(0, 5).map((r) => (
                <a
                  key={r.id}
                  className="row"
                  href={"/admin/agent-activity?run=" + r.id}
                >
                  <div>
                    {pretty(r.intent)}
                    <p>
                      {r.status} · {r.latency_ms} ms
                    </p>
                  </div>
                  <ArrowUpRight />
                </a>
              ))}
            </div>
          </div>
        </>
      ) : (
        <div className="split mt-8">
          <div>
            <h3>My registrations</h3>
            <Rows list={list} />
          </div>
          <div>
            <h3>Saved events</h3>
            <Rows list={c.events.filter((e) => c.bookmarks.includes(e.id))} />
          </div>
        </div>
      )}
    </section>
  );
}
