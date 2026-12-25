"use client";
import { ReactNode, useEffect, useState } from "react";
import {
  LayoutDashboard,
  CalendarDays,
  MapPin,
  ClipboardList,
  Bot,
  Users,
  ShieldCheck,
  ChartColumn,
  PanelLeft,
  Sun,
  Moon,
  LogOut,
} from "lucide-react";
import { Context, api } from "./lib";
import { Brand, Modal, Submit, field, Do } from "./ui";

const workspace = [
  ["dashboard", "/dashboard", "Dashboard", LayoutDashboard],
  ["events", "/events", "Events", CalendarDays],
  ["venues", "/venues", "Venues", MapPin],
  ["registrations", "/registrations", "My Registrations", ClipboardList],
  ["ai-assistant", "/ai-assistant", "AI Assistant", Bot],
] as const;
const admin = [
  ["admin/overview", "/admin/overview", "Overview", ChartColumn],
  ["admin/users", "/admin/users", "Users", Users],
  [
    "admin/agent-activity",
    "/admin/agent-activity",
    "Agent Activity",
    ShieldCheck,
  ],
] as const;
const titles: Record<string, string> = Object.fromEntries(
  [...workspace, ...admin].map(([key, , name]) => [key, name]),
);

function ThemeToggle() {
  return (
    <button
      className="themeToggle"
      type="button"
      onClick={() => {
        const root = document.documentElement;
        const mode = root.dataset.theme === "light" ? "dark" : "light";
        root.dataset.theme = mode;
        document.cookie =
          "eventhub-theme=" + mode + "; Path=/; Max-Age=31536000; SameSite=Lax";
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
  );
}

export default function Shell({
  ctx,
  children,
}: {
  ctx: Context;
  children: ReactNode;
}) {
  const { user, page } = ctx,
    [toggled, setToggled] = useState(false),
    [leaving, setLeaving] = useState(false);
  // Pages are full loads, so show a progress bar as soon as a link is clicked.
  useEffect(() => {
    const go = (e: MouseEvent) => {
      const link = (e.target as Element).closest?.("a");
      if (
        !link ||
        e.defaultPrevented ||
        e.metaKey ||
        e.ctrlKey ||
        e.shiftKey ||
        e.button !== 0 ||
        link.target === "_blank" ||
        link.origin !== location.origin ||
        link.pathname + link.search === location.pathname + location.search
      )
        return;
      setLeaving(true);
    };
    const reset = () => setLeaving(false);
    document.addEventListener("click", go);
    window.addEventListener("pageshow", reset);
    return () => {
      document.removeEventListener("click", go);
      window.removeEventListener("pageshow", reset);
    };
  }, []);
  const active = (key: string) =>
    key.startsWith("admin/")
      ? page === key
      : page === key || page.startsWith(key + "/");
  const item = ([key, href, name, Icon]: readonly [
    string,
    string,
    string,
    typeof Bot,
  ]) => (
    <a
      key={key}
      href={href}
      className={"navitem" + (active(key) ? " active" : "")}
      aria-current={active(key) ? "page" : undefined}
    >
      <Icon aria-hidden="true" />
      {name}
    </a>
  );
  return (
    <div className={"shell" + (toggled ? " toggled" : "")}>
      {leaving && (
        <div className="navbar" role="progressbar" aria-label="Loading page" />
      )}
      <aside className="side" aria-label="Main navigation">
        <Brand />
        <div className="group">Workspace</div>
        {workspace.map(item)}
        {ctx.admin && (
          <>
            <div className="group">Admin</div>
            {admin.map(item)}
          </>
        )}
        <div className="sidefoot">EventHub · Smart Event Management</div>
      </aside>
      <div className="stage">
        <div className="topbar">
          <button
            className="iconbtn"
            aria-label="Toggle sidebar"
            aria-expanded={!toggled}
            onClick={() => setToggled(!toggled)}
          >
            <PanelLeft />
          </button>
          <span className="divider" />
          <b className="pagetitle">{titles[page] ?? "Event details"}</b>
          <div className="topright">
            <a
              className="iconbtn"
              href="/ai-assistant"
              aria-label="AI Assistant"
            >
              <Bot />
            </a>
            <ThemeToggle />
            {user && (
              <Modal
                style="avatar"
                label={user.name.trim().charAt(0).toUpperCase() || "U"}
                title="Your profile"
              >
                {() => (
                  <>
                    <p className="muted">
                      {user.name} · {user.role === "ADMIN" ? "Admin" : "Member"}
                    </p>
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
                      <LogOut /> Log out
                    </Do>
                  </>
                )}
              </Modal>
            )}
          </div>
        </div>
        <main>{children}</main>
      </div>
    </div>
  );
}
