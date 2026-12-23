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
  return (
    <div className="panel trace">
      {err ? (
        <button onClick={() => bump(retry + 1)}>Retry · {err}</button>
      ) : !trace ? (
        <p>Loading trace…</p>
      ) : (
        <>
          <h3>{pretty(trace.intent)}</h3>
          <p>
            Run {trace.id}
            <br />
            Request {trace.request_id}
            <br />
            User {trace.user_id}
            <br />
            {when(trace.started_at)} · {trace.latency_ms} ms
          </p>
          <p>
            Request summary · {trace.request}
            <br />
            Response summary · {trace.response}
          </p>
          {trace.error && (
            <p role="alert">Request failed · HTTP {trace.error}</p>
          )}
          {trace.calls.map((x) => (
            <div className="step" key={x.position}>
              <b>
                {x.position}. {x.tool}
              </b>{" "}
              · {x.latency_ms} ms
              <p>
                Input · {JSON.stringify(x.input)}
                <br />
                Result · {JSON.stringify(x.output)}
              </p>
              {x.error && <span role="alert">{x.error}</span>}
            </div>
          ))}
          {!trace.calls.length && <p>No tool calls.</p>}
        </>
      )}
    </div>
  );
}
export function Activity(c: Context) {
  const [id, set] = useState(
      () => new URLSearchParams(location.search).get("run") || "",
    ),
    [q, find] = useState("");
  const rows = c.runs.filter((r) =>
    [r.intent, r.id, r.request_id, r.status, r.user_id]
      .join(" ")
      .toLowerCase()
      .includes(q.toLowerCase()),
  );
  return (
    <section className="page">
      <Heading title="Agent activity" over="Admin workspace">
        <Do action={c.refresh}>Refresh</Do>
      </Heading>
      <label>
        Find a recent run
        <input
          type="search"
          placeholder="Run ID, user ID, intent or status"
          value={q}
          onChange={(e) => find(e.target.value)}
        />
      </label>
      <div className="split">
        <div>
          {rows.map((r) => (
            <div key={r.id}>
              <button
                className={
                  "row w-full text-left " + (id === r.id ? "selected" : "")
                }
                onClick={() => set(id === r.id ? "" : r.id)}
                aria-expanded={id === r.id}
              >
                <div>
                  <h3>{pretty(r.intent)}</h3>
                  <p>
                    {when(r.started_at)} · {r.status} · {r.latency_ms} ms
                  </p>
                  <small>{r.id}</small>
                </div>
                <ArrowUpRight />
              </button>
              {id === r.id && (
                <div className="narrow">
                  <TracePanel id={id} />
                </div>
              )}
            </div>
          ))}
          {!rows.length && <Empty>No matching runs.</Empty>}
        </div>
        <aside className="wide">
          {id ? (
            <TracePanel key={id} id={id} />
          ) : (
            <Empty>Select a run for its ordered tool calls.</Empty>
          )}
        </aside>
      </div>
    </section>
  );
}
