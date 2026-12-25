"use client";
import { useState, useRef, useEffect, useCallback } from "react";
import { Sun, Moon, Menu, X, ArrowUpRight } from "lucide-react";
import { Props, Context, api, load, empty, message } from "./lib";
import { Brand, Modal, Submit, field, Do } from "./ui";
import { Hero, Browser, Detail, Dashboard, Passes } from "./Events";
import { Venues, Users, Activity } from "./Manage";
import AdminOverview from "./Overview";
import DiscoverFooter from "./DiscoverFooter";
import Discover from "./Discover";
import Assistant from "./Assistant";
import Shell from "./Shell";

function Auth({ register }: { register: boolean }) {
  return (
    <div
      className="auth"
      style={{
        backgroundImage:
          "linear-gradient(90deg,#03110bd9,transparent),url(/hero.png)",
      }}
    >
      <div className="panel">
        <div className="eyebrow mb-4">EventHub · India</div>
        <h2>{register ? "Get started" : "Welcome back"}</h2>
        <p>
          {register
            ? "Create a free account to join events."
            : "Log in to manage your events."}
        </p>
        <Submit
          label={register ? "Create account" : "Log in"}
          action={async (d) => {
            const email = field(d, "email"),
              password = d.get("password");
            if (register)
              await api("/auth/register", "POST", {
                email,
                password,
                name: field(d, "name"),
              });
            await api("/auth/login", "POST", { email, password });
            const target = new URLSearchParams(location.search).get("next");
            location.replace(
              target &&
                /^\/(events(\/[\da-f-]+)?|dashboard|venues|ai-assistant|registrations|admin\/(overview|users|agent-activity))$/.test(
                  target,
                )
                ? target
                : "/dashboard",
            );
          }}
        >
          {register && (
            <label>
              Name
              <input name="name" required autoComplete="name" />
            </label>
          )}
          <label>
            Email address
            <input name="email" type="email" autoComplete="email" required />
          </label>
          <label>
            Password
            <input
              name="password"
              type="password"
              minLength={10}
              maxLength={128}
              autoComplete={register ? "new-password" : "current-password"}
              required
              placeholder="At least 10 characters"
            />
          </label>
        </Submit>
        <p className="mt-5">
          <a
            className="mint"
            href={register ? "/login" : "/register"}
            onClick={(e) => {
              e.preventDefault();
              location.assign(e.currentTarget.pathname + location.search);
            }}
          >
            {register
              ? "Already registered? Log in"
              : "New here? Create an account"}
          </a>
        </p>
      </div>
    </div>
  );
}
function Header({ user, page, admin }: Context) {
  const [open, set] = useState(false);
  const links = [
    ["/", "Discover"],
    ["/events", "Events"],
    ["/venues", "Venues"],
    ["/dashboard", "Dashboard"],
    ["/ai-assistant", "AI Assistant"],
  ];
  useEffect(() => {
    const close = (e: KeyboardEvent) => {
      if (e.key === "Escape") set(false);
    };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, []);
  return (
    <header id="top">
      <Brand />
      {page !== "home" && (
        <nav className={open ? "open" : ""}>
          {links.map(([url, name]) => (
            <a
              key={url}
              className={
                url === (page === "home" ? "/" : "/" + page.split("/")[0])
                  ? "active"
                  : ""
              }
              href={url}
            >
              {name}
            </a>
          ))}
          {open && (
            <>
              <a href="/registrations">My registrations</a>
              {admin && (
                <>
                  <a href="/admin/overview">Overview</a>
                  <a href="/admin/users">Users</a>
                  <a href="/admin/agent-activity">Agent activity</a>
                </>
              )}
            </>
          )}
        </nav>
      )}
      <div className="actions flex">
        <button
          className="themeToggle"
          type="button"
          onClick={() => {
            const root = document.documentElement;
            const mode = root.dataset.theme === "light" ? "dark" : "light";
            root.dataset.theme = mode;
            document.cookie =
              "eventhub-theme=" +
              mode +
              "; Path=/; Max-Age=31536000; SameSite=Lax";
          }}
        >
          <span className="sun">
            <Sun size={19} aria-hidden="true" />
            <span className="sr-only">Switch to light mode</span>
          </span>
          <span className="moon">
            <Moon size={19} aria-hidden="true" />
            <span className="sr-only">Switch to dark mode</span>
          </span>
        </button>
        {user ? (
          <>
            <Modal
              style="profile"
              label={user.name.split(" ")[0]}
              title="Your profile"
            >
              {() => (
                <>
                  <Submit
                    label="Save profile"
                    action={async (d) => {
                      await api("/auth/me", "PUT", {
                        name: field(d, "name"),
                        email: field(d, "email"),
                      });
                      location.reload();
                    }}
                  >
                    <label>
                      Name
                      <input name="name" required defaultValue={user.name} />
                    </label>
                    <label>
                      Email
                      <input
                        name="email"
                        required
                        type="email"
                        defaultValue={user.email}
                      />
                    </label>
                  </Submit>
                  <Do
                    style="btn ghost mt-3"
                    action={async () => {
                      await api("/logout", "POST");
                      location.replace("/");
                    }}
                  >
                    Log out
                  </Do>
                </>
              )}
            </Modal>
            <a className="btn small" href="/dashboard">
              {page === "home" ? "Open dashboard" : "My events"}
            </a>
          </>
        ) : (
          <>
            <a href="/login">Log in</a>
            <a className="btn small" href="/register">
              Get started <ArrowUpRight />
            </a>
          </>
        )}
        {page !== "home" && (
          <button
            className="menu"
            aria-label="Menu"
            aria-expanded={open}
            onClick={() => set(!open)}
          >
            {open ? <X /> : <Menu />}
          </button>
        )}
      </div>
    </header>
  );
}
export default function Site(props: Props) {
  const { page, user, id } = props;
  const [data, set] = useState(empty),
    [error, fail] = useState(""),
    [busy, start] = useState(true),
    [notice, say] = useState("");
  const seq = useRef(0),
    timer = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
  const notify = (s: string) => {
    say(s);
    clearTimeout(timer.current);
    timer.current = setTimeout(() => say(""), 3200);
  };
  const refresh = useCallback(async () => {
    const n = ++seq.current;
    try {
      const response = await load({ page, user, id });
      if (n === seq.current) {
        set(response);
        fail("");
      }
    } catch (err) {
      if (n === seq.current) fail(message(err));
    } finally {
      if (n === seq.current) start(false);
    }
  }, [page, user, id]);
  useEffect(() => {
    refresh();
    const restore = (e: PageTransitionEvent) => {
      if (e.persisted) location.reload();
    };
    const visible = () => {
      if (!document.hidden) refresh();
    };
    window.addEventListener("pageshow", restore);
    document.addEventListener("visibilitychange", visible);
    return () => {
      window.removeEventListener("pageshow", restore);
      document.removeEventListener("visibilitychange", visible);
    };
  }, [refresh]);
  const ctx = {
    ...props,
    ...data,
    admin: user?.role === "ADMIN",
    refresh,
    notify,
  };
  const auth = page === "login" || page === "register";
  const content = (
    <>
      {page === "home" && <Hero {...ctx} />}

      {auth ? (
        <Auth register={page === "register"} />
      ) : error ? (
        <section className={page === "home" ? "" : "page"}>
          <p role="alert">{error}</p>
          <button className="btn" onClick={refresh}>
            Retry
          </button>
        </section>
      ) : busy ? (
        <section className={page === "home" ? "" : "page"}></section>
      ) : page === "home" ? (
        <Discover {...ctx} />
      ) : page === "events" ? (
        <Browser {...ctx} />
      ) : page === "dashboard" ? (
        <Dashboard {...ctx} />
      ) : page === "registrations" ? (
        <Passes {...ctx} />
      ) : page === "venues" ? (
        <Venues {...ctx} />
      ) : page === "ai-assistant" ? (
        <Assistant {...ctx} />
      ) : page === "admin/overview" ? (
        <AdminOverview {...ctx} />
      ) : page === "admin/users" ? (
        <Users {...ctx} />
      ) : page === "admin/agent-activity" ? (
        <Activity {...ctx} />
      ) : (
        <Detail {...ctx} />
      )}
    </>
  );
  const shell = !!user && page !== "home" && !auth;
  return (
    <>
      {shell ? (
        <Shell ctx={ctx}>{content}</Shell>
      ) : (
        <>
          <Header {...ctx} />
          <main>{content}</main>
        </>
      )}

      {shell ? null : page === "home" ? (
        <DiscoverFooter admin={ctx.admin} />
      ) : (
        <footer>
          <Brand />
          {user && <a href="/registrations">My registrations</a>}
          {ctx.admin && (
            <>
              <a href="/admin/overview">Overview</a>
              <a href="/admin/users">Users</a>
              <a href="/admin/agent-activity">Agent activity</a>
            </>
          )}
          <a href="/ai-assistant">AI Assistant</a>
          <a href="/#faq">FAQ</a>
          <span>India</span>
        </footer>
      )}
      <div id="notice" role="status">
        {notice}
      </div>
    </>
  );
}
