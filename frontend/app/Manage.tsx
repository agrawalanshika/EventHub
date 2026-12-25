import { useState, useEffect } from "react";
import { DateTime } from "luxon";
import { ArrowUpRight } from "lucide-react";
import {
  Context,
  EventItem,
  Run,
  Venue,
  User,
  api,
  categories,
  when,
  pretty,
  message,
} from "./lib";
import { Heading, Empty, Do, Modal, Submit, field } from "./ui";
function textInput(name: string, label: string, value = "", type = "text") {
  return (
    <label>
      {label}
      <input
        required
        name={name}
        type={type}
        defaultValue={value}
        min={type === "number" ? 1 : undefined}
        max={type === "number" ? 2147483647 : undefined}
        minLength={type === "password" ? 10 : 1}
        maxLength={type === "password" ? 128 : 5000}
      />
    </label>
  );
}
function interval(d: FormData) {
  const zone = field(d, "timezone");
  const start = DateTime.fromISO(field(d, "start"), { zone }),
    end = DateTime.fromISO(field(d, "end"), { zone });
  if (
    !start.isValid ||
    !end.isValid ||
    !zone ||
    start.toFormat("yyyy-MM-dd'T'HH:mm") !== field(d, "start").slice(0, 16) ||
    end.toFormat("yyyy-MM-dd'T'HH:mm") !== field(d, "end").slice(0, 16)
  )
    throw Error("Check the time and IANA timezone.");
  if (end <= start) throw Error("Choose an end after the start.");
  return {
    timezone: zone,
    starts_at: start.toISO(),
    ends_at: end.toISO(),
    date: start.toISODate(),
    time: start.toFormat("HH:mm:ss"),
  };
}
function Times({ event: e }: { event?: EventItem }) {
  const zone = e?.timezone || "Asia/Kolkata";
  function local(iso?: string) {
    return iso
      ? DateTime.fromISO(iso, { zone }).toFormat("yyyy-MM-dd'T'HH:mm:ss")
      : "";
  }
  return (
    <>
      <label>
        Starts
        <input
          name="start"
          type="datetime-local"
          step="1"
          required
          defaultValue={local(e?.starts_at)}
        />
      </label>
      <label>
        Ends
        <input
          name="end"
          type="datetime-local"
          step="1"
          required
          defaultValue={local(e?.ends_at)}
        />
      </label>
      {textInput("timezone", "Timezone", zone)}
    </>
  );
}
export function EventEditor({
  c,
  event: e,
}: {
  c: Context;
  event?: EventItem;
}) {
  return (
    <Modal style="btn small" label={e ? "Edit event" : "Create event"}>
      {(close) =>
        !c.venues.some((v) => v.active) ? (
          <a href="/venues">Create a venue first ↗</a>
        ) : (
          <Submit
            label="Save event"
            action={async (d) => {
              const dates = interval(d);
              if (Date.parse(dates.starts_at!) <= Date.now())
                throw Error("Choose a start in the future.");
              const venue = c.venues.find((v) => v.id === field(d, "venue_id")),
                capacity = Number(field(d, "capacity"));
              if (!venue || venue.capacity < capacity)
                throw Error("Capacity exceeds the selected venue.");
              const data = {
                ...dates,
                title: field(d, "title"),
                description: field(d, "description"),
                venue_id: venue.id,
                capacity,
                category: field(d, "category"),
              };
              const item = await api<EventItem>(
                e ? "/events/" + e.id : "/events",
                e ? "PUT" : "POST",
                data,
              );
              close();
              if (e) {
                await c.refresh();
                c.notify("Event updated");
              } else location.assign("/events/" + item.id);
            }}
          >
            {textInput("title", "Title", e?.title)}
            <label>
              Description
              <textarea
                name="description"
                required
                maxLength={5000}
                defaultValue={e?.description}
              />
            </label>
            <label>
              Category
              <select name="category" defaultValue={e?.category || "Other"}>
                {categories.map((v) => (
                  <option key={v}>{v}</option>
                ))}
              </select>
            </label>
            <label>
              Venue
              <select name="venue_id" required defaultValue={e?.venue_id}>
                {c.venues
                  .filter((v) => v.active)
                  .map((v) => (
                    <option key={v.id} value={v.id}>
                      {v.name} · {v.capacity} seats
                    </option>
                  ))}
              </select>
            </label>
            {textInput(
              "capacity",
              "Capacity",
              e ? String(e.capacity) : "",
              "number",
            )}
            <Times event={e} />
          </Submit>
        )
      }
    </Modal>
  );
}
function VenueEditor({ c, v }: { c: Context; v?: Venue }) {
  return (
    <Modal label={v ? "Edit venue" : "Add venue"}>
      {(close) => (
        <Submit
          label="Save venue"
          action={async (d) => {
            await api(v ? "/venues/" + v.id : "/venues", v ? "PUT" : "POST", {
              name: field(d, "name"),
              capacity: Number(field(d, "capacity")),
              location: field(d, "location"),
            });
            close();
            await c.refresh();
            c.notify("Venue saved");
          }}
        >
          {textInput("name", "Venue name", v?.name)}
          {textInput("location", "Location", v?.location)}
          {textInput(
            "capacity",
            "Capacity",
            v ? String(v.capacity) : "",
            "number",
          )}
        </Submit>
      )}
    </Modal>
  );
}
function Availability({ v }: { v: Venue }) {
  const [result, set] = useState("");
  return (
    <Modal label="Check availability" title={v.name}>
      {() => (
        <div onChange={() => set("")}>
          <Submit
            label="Check time"
            action={async (d) => {
              set("");
              const { starts_at, ends_at } = interval(d);
              const query = new URLSearchParams({
                starts_at: starts_at!,
                ends_at: ends_at!,
              });
              const data = await api<{ available: boolean }>(
                "/venues/" + v.id + "/availability?" + query,
              );
              set(
                data.available
                  ? "Available for this time"
                  : "Unavailable for this time",
              );
            }}
          >
            <Times />
          </Submit>
          <p role="status">{result}</p>
        </div>
      )}
    </Modal>
  );
}
const venueImages = new Map<string, string>([
  ["Echo Arena", "/venues/0.jpg"],
  ["Bengaluru Tech Park", "/venues/1.jpg"],
  ["The Studio", "/venues/23.jpg"],
  ["City Stadium", "/venues/3.jpg"],
  ["Riverfront Stage", "/venues/4.jpg"],
  ["Lodhi Design House", "/venues/2.jpg"],
  ["Cyber Park Forum", "/venues/6.jpg"],
  ["Studio Nine", "/venues/7.jpg"],
  ["Aravali Sports Park", "/venues/8.jpg"],
  ["Harbour Sessions", "/venues/9.jpg"],
  ["Mill Loft", "/venues/10.jpg"],
  ["Westside Lab", "/venues/11.jpg"],
  ["Deccan Forum", "/venues/12.jpg"],
  ["Marina Courtyard", "/venues/13.jpg"],
  ["Eastbank Arts", "/venues/19.jpg"],
  ["Pink City Atelier", "/venues/15.jpg"],
  ["Sabarmati Field", "/venues/16.jpg"],
  ["Canal House", "/work.jpg"],
]);
function venuePhoto(name: string, id: string) {
  const fallback = [
    "/art.jpg",
    "/tech.jpg",
    "/live.jpg",
    "/night.jpg",
    "/music.jpg",
  ];
  return (
    venueImages.get(name) ??
    fallback[parseInt(id.slice(0, 6), 16) % fallback.length]
  );
}
export function Venues(c: Context) {
  return (
    <section className="page">
      <Heading over="Across India" title="Venues">
        {c.admin && <VenueEditor c={c} />}
      </Heading>
      <div className="grid">
        {c.venues
          .filter((v) => v.active || c.admin)
          .map((v) => (
            <article className="card" key={v.id}>
              <a href={"/events?venue=" + v.id} className="photo">
                <img alt={v.name} src={venuePhoto(v.name, v.id)} />
              </a>
              <div className="tiny">
                {v.capacity} seats {v.active ? "" : " · retired"}
              </div>
              <h3>{v.name}</h3>
              <p>{v.location}</p>
              {v.active && (
                <div className="chips">
                  <a className="link" href={"/events?venue=" + v.id}>
                    See events
                    <ArrowUpRight />
                  </a>
                  <Availability v={v} />
                  {c.admin && (
                    <>
                      <VenueEditor c={c} v={v} />
                      <Do
                        confirmText={"Retire " + v.name + "?"}
                        action={async () => {
                          await api("/venues/" + v.id, "DELETE");
                          await c.refresh();
                        }}
                      >
                        Retire
                      </Do>
                    </>
                  )}
                </div>
              )}
            </article>
          ))}
        {!c.venues.some((v) => v.active || c.admin) && (
          <Empty>No active venues.</Empty>
        )}
      </div>
    </section>
  );
}
function UserEditor({ c, u }: { c: Context; u?: User }) {
  return (
    <Modal label={u ? "Edit user" : "Add user"}>
      {(close) => (
        <Submit
          label="Save user"
          action={async (d) => {
            const data = {
              name: field(d, "name"),
              email: field(d, "email"),
              role: field(d, "role"),
              ...(u
                ? { active: d.has("active") }
                : { password: d.get("password") }),
            };
            await api(
              u ? "/users/" + u.id : "/users",
              u ? "PUT" : "POST",
              data,
            );
            close();
            if (u?.id === c.user?.id) location.reload();
            else await c.refresh();
          }}
        >
          {textInput("name", "Name", u?.name)}
          {textInput("email", "Email", u?.email, "email")}
          <label>
            Role
            <select name="role" defaultValue={u?.role}>
              <option>USER</option>
              <option>ADMIN</option>
            </select>
          </label>
          {u ? (
            <label className="flex">
              <input type="checkbox" defaultChecked={u.active} name="active" />
              Active
            </label>
          ) : (
            textInput("password", "Password", "", "password")
          )}
        </Submit>
      )}
    </Modal>
  );
}
export function Users(c: Context) {
  const [q, set] = useState("");
  const users = c.users.filter((u) =>
    [u.name, u.email, u.role].join(" ").toLowerCase().includes(q.toLowerCase()),
  );
  return (
    <section className="page">
      <Heading over="Admin workspace" title="User management">
        <UserEditor c={c} />
      </Heading>
      <input
        aria-label="Find users"
        placeholder="Find users"
        value={q}
        onChange={(e) => set(e.target.value)}
      />
      {users.map((u) => (
        <div className="row" key={u.id}>
          <div>
            <h3>{u.name}</h3>
            <p>
              {u.email} · {u.role} · {u.active ? "Active" : "Inactive"}
            </p>
          </div>
          <UserEditor c={c} u={u} />
          {u.active && u.id !== c.user?.id && (
            <Do
              confirmText={"Deactivate " + u.name + "?"}
              action={async () => {
                await api("/users/" + u.id, "DELETE");
                await c.refresh();
              }}
            >
              Deactivate
            </Do>
          )}
        </div>
      ))}
      {!users.length && <Empty>No matching accounts.</Empty>}
    </section>
  );
}

type Trace = Run & {
  request: string;
  response: string;
  calls: {
    position: number;
    tool: string;
    input: Record<string, unknown>;
    output: Record<string, unknown>;
    error: string | null;
    latency_ms: number;
  }[];
};
const label = (key: string) =>
  key
    .replace(/_id$/, " ID")
    .replace(/_/g, " ")
    .replace(/^./, (c) => c.toUpperCase());
const shortId = (v: unknown) => {
  const s = String(v);
  return /^[\da-f]{8}-/i.test(s) ? s.slice(0, 8) + "…" : s;
};
function describe(out: Record<string, unknown>) {
  const facts: string[] = [];
  const matches = Number(out.matches ?? 0);
  if (matches)
    facts.push(
      matches + (matches === 1 ? " event matched" : " events matched"),
    );
  if (out.available !== null && out.available !== undefined)
    facts.push(
      typeof out.available === "boolean"
        ? out.available
          ? "Seats available"
          : "No seats left"
        : "Seats available: " + out.available,
    );
  if (out.condition) facts.push("Condition: " + pretty(String(out.condition)));
  if (out.clarification) facts.push("Asked the user to clarify");
  return facts.length ? facts : ["Completed with no extra details"];
}
function TracePanel({ id }: { id: string }) {
  const [trace, set] = useState<Trace>(),
    [err, fail] = useState(""),
    [retry, bump] = useState(0);
  useEffect(() => {
    let active = true;
    fail("");
    api<Trace>("/agent-runs/" + id + "/trace")
      .then((data) => {
        if (active) set(data);
      })
      .catch((e) => fail(message(e)));
    return () => {
      active = false;
    };
  }, [id, retry]);
  if (err)
    return <button onClick={() => bump(retry + 1)}>Retry · {err}</button>;
  if (!trace) return <p className="muted">Loading activity…</p>;
  const [kind, size] = trace.request.split(" - "),
    [outcome, reply] = trace.response.split(" - ");
  const meta: [string, string][] = [
    ["Run ID", trace.id],
    ["Request ID", trace.request_id],
    ["User ID", trace.user_id],
    ["Time", when(trace.started_at)],
    ["Total latency", trace.latency_ms + " ms"],
  ];
  return (
    <div className="trace-body">
      <dl className="facts">
        {meta.map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd title={v}>{v}</dd>
          </div>
        ))}
      </dl>
      <div className="flow">
        <div>
          <small>Request</small>
          <b>{pretty(kind)}</b>
          <span>{size}</span>
        </div>
        <span aria-hidden>→</span>
        <div>
          <small>Response</small>
          <b>{pretty(outcome)}</b>
          <span>{reply}</span>
        </div>
      </div>
      {trace.error && <p role="alert">Request failed · HTTP {trace.error}</p>}
      <h4>Tool calls</h4>
      {trace.calls.map((x) => (
        <div className="step" key={x.position}>
          <div className="step-head">
            <b>
              {x.position}. {x.tool}
            </b>
            <small>{x.latency_ms} ms</small>
          </div>
          <ul className="kv">
            {Object.entries(x.input).map(([k, v]) => (
              <li key={k} title={String(v)}>
                <small>{label(k)}</small> {shortId(v)}
              </li>
            ))}
          </ul>
          <p className="result">{describe(x.output).join(" · ")}</p>
          {x.error && <span role="alert">{x.error}</span>}
        </div>
      ))}
      {!trace.calls.length && <p>No tool calls — answered without a tool.</p>}
    </div>
  );
}
const runStatus = (s: string) =>
  s === "completed" ? "ok" : s === "failed" ? "error" : pretty(s);
const stamp = (iso: string) => {
  const d = new Date(iso),
    two = (n: number) => String(n).padStart(2, "0");
  return `${two(d.getMonth() + 1)}-${two(d.getDate())} ${two(d.getHours())}:${two(d.getMinutes())}`;
};
const dayOf = (iso: string) => {
  const d = new Date(iso);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
const percentile = (values: number[], p: number) => {
  if (!values.length) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  return sorted[
    Math.min(sorted.length - 1, Math.ceil((p / 100) * sorted.length) - 1)
  ];
};
export function Activity(c: Context) {
  const [id, set] = useState(
      () => new URLSearchParams(location.search).get("run") || "",
    ),
    [status, setStatus] = useState("all"),
    [tool, setTool] = useState(""),
    [from, setFrom] = useState(""),
    [to, setTo] = useState("");
  const rows = c.runs
    .filter((r) => {
      const day = dayOf(r.started_at);
      return (
        (status === "all" || runStatus(r.status) === status) &&
        (!tool ||
          [r.intent, ...(r.tool_names ?? [])]
            .join(" ")
            .toLowerCase()
            .includes(tool.toLowerCase())) &&
        (!from || day >= from) &&
        (!to || day <= to)
      );
    })
    .sort((a, b) => +new Date(b.started_at) - +new Date(a.started_at));
  const latencies = rows.map((r) => r.latency_ms),
    errors = rows.filter((r) => r.status === "failed").length;
  const stats: [string, string][] = [
    ["Runs (current view)", String(rows.length)],
    [
      "Error rate",
      rows.length ? Math.round((errors / rows.length) * 100) + "%" : "0%",
    ],
    ["p50 latency", percentile(latencies, 50) + " ms"],
    ["p95 latency", percentile(latencies, 95) + " ms"],
  ];
  return (
    <section className="page">
      <Heading title="Agent Activity" over="Admin workspace">
        <Do action={c.refresh}>Refresh</Do>
      </Heading>
      <p className="lede">
        Inspect LangGraph agent runs, tool calls, latency, and errors.
      </p>
      <div className="statrow">
        {stats.map(([name, value]) => (
          <div className="statcard" key={name}>
            <small>{name}</small>
            <b>{value}</b>
          </div>
        ))}
      </div>
      <div className="filters">
        <select
          aria-label="Status"
          value={status}
          onChange={(e) => setStatus(e.target.value)}
        >
          <option value="all">All statuses</option>
          <option value="ok">ok</option>
          <option value="clarify">clarification</option>
          <option value="error">error</option>
        </select>
        <input
          type="search"
          aria-label="Filter by tool name"
          placeholder="Filter by tool name…"
          value={tool}
          onChange={(e) => setTool(e.target.value)}
        />
        <input
          type="date"
          aria-label="From date"
          value={from}
          onChange={(e) => setFrom(e.target.value)}
        />
        <input
          type="date"
          aria-label="To date"
          value={to}
          onChange={(e) => setTo(e.target.value)}
        />
      </div>
      <div className="tablecard">
        <table className="runs">
          <thead>
            <tr>
              <th>Time</th>
              <th>User</th>
              <th>Request</th>
              <th>Intent</th>
              <th>Tools</th>
              <th>Latency</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => {
              const open = id === r.id,
                state = runStatus(r.status);
              return [
                <tr
                  key={r.id}
                  className={open ? "open" : ""}
                  tabIndex={0}
                  aria-expanded={open}
                  onClick={() => set(open ? "" : r.id)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      set(open ? "" : r.id);
                    }
                  }}
                >
                  <td className="muted">{stamp(r.started_at)}</td>
                  <td>{r.user_name || r.user_id.slice(0, 8)}</td>
                  <td className="req" title={r.preview}>
                    {r.preview || "—"}
                  </td>
                  <td className="muted">{pretty(r.intent)}</td>
                  <td>{r.tool_names?.length ?? 0}</td>
                  <td>{r.latency_ms} ms</td>
                  <td>
                    <span className={"badge " + state}>{state}</span>
                  </td>
                </tr>,
                open && (
                  <tr key={r.id + "-detail"} className="detail-row">
                    <td colSpan={7}>
                      <TracePanel key={r.id} id={r.id} />
                      <button className="hide-run" onClick={() => set("")}>
                        Hide activity
                      </button>
                    </td>
                  </tr>
                ),
              ];
            })}
          </tbody>
        </table>
        {!rows.length && <Empty>No matching runs.</Empty>}
      </div>
    </section>
  );
}
