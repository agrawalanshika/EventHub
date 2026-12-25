import { useState, useRef, useEffect, FormEvent, ReactNode } from "react";
import { ArrowUpRight, X, MapPin, Clock3 } from "lucide-react";
import { EventItem, message, time } from "./lib";
export function Brand() {
  return (
    <a className="brand" href="/">
      <svg viewBox="0 0 36 36" fill="currentColor" aria-hidden="true">
        <path d="M1 29 13 6h8L9 29zm12 0L25 6h8L21 29zm12 0 7-13 4 7-3 6z" />
      </svg>
      EventHub
    </a>
  );
}
export function Heading({
  title,
  over,
  children,
}: {
  title: string;
  over: string;
  children?: ReactNode;
}) {
  return (
    <div className="heading">
      <div>
        <div className="eyebrow">{over}</div>
        <h2>{title}</h2>
      </div>
      {children}
    </div>
  );
}
export function LinkTo({
  href,
  children,
}: {
  href: string;
  children: ReactNode;
}) {
  return (
    <a className="link" href={href}>
      {children}
      <ArrowUpRight />
    </a>
  );
}
export function Meta({ e }: { e: EventItem }) {
  return (
    <div className="meta">
      <MapPin />
      {[e.venue_name, e.city].filter(Boolean).join(", ")}
      <span>·</span>
      <Clock3 />
      {time(e)}
    </div>
  );
}
export function Empty({ children }: { children: ReactNode }) {
  return <p className="empty">{children}</p>;
}
export function Submit({
  children,
  label,
  action,
}: {
  children: ReactNode;
  label: string;
  action: (data: FormData) => Promise<void>;
}) {
  const [busy, set] = useState(false),
    [error, fail] = useState("");
  async function send(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (busy) return;
    set(true);
    fail("");
    try {
      await action(new FormData(e.currentTarget));
    } catch (err) {
      fail(message(err));
    } finally {
      set(false);
    }
  }
  return (
    <form onSubmit={send}>
      {children}
      {error && <p role="alert">{error}</p>}
      <button className="btn" disabled={busy}>
        {busy ? "Working…" : label}
      </button>
    </form>
  );
}
export function Do({
  action,
  children,
  confirmText,
  style = "chip",
}: {
  action: () => Promise<void>;
  children: ReactNode;
  confirmText?: string;
  style?: string;
}) {
  const [busy, set] = useState(false),
    [error, fail] = useState("");
  return (
    <>
      <button
        className={style}
        disabled={busy}
        onClick={async () => {
          if (busy || (confirmText && !confirm(confirmText))) return;
          set(true);
          fail("");
          try {
            await action();
          } catch (err) {
            fail(message(err));
          } finally {
            set(false);
          }
        }}
      >
        {busy ? "Working…" : children}
      </button>
      {error && <span role="alert">{error}</span>}
    </>
  );
}
export function Modal({
  label,
  title,
  children,
  style = "chip",
}: {
  label: string;
  title?: string;
  children: (close: () => void) => ReactNode;
  style?: string;
}) {
  const dialog = useRef<HTMLDialogElement>(null),
    [open, set] = useState(false);
  useEffect(() => {
    if (open) dialog.current?.showModal();
  }, [open]);
  return (
    <>
      <button className={style} onClick={() => set(true)}>
        {label}
      </button>
      {open && (
        <dialog
          ref={dialog}
          className="panel"
          aria-label={title || label}
          onClose={() => set(false)}
        >
          <div className="heading">
            <h3>{title || label}</h3>
            <button
              className="circle"
              aria-label="Close"
              onClick={() => dialog.current?.close()}
            >
              <X />
            </button>
          </div>
          {children(() => dialog.current?.close())}
        </dialog>
      )}
    </>
  );
}
export function field(d: FormData, key: string) {
  return String(d.get(key) ?? "").trim();
}
