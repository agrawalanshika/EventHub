import { useState, useEffect, useRef, useCallback } from "react";
import { Sparkles, ArrowUp, ArrowUpRight } from "lucide-react";
import { api, ApiError, Context, Citation, message } from "./lib";
import ChatPicker, { ChatThread } from "./ChatPicker";
import { Reveal, Thinking } from "./ChatBits";
type Turn = {
  message: string;
  final_response: string;
  run_id: string;
  request_id: string;
  status: string;
  citations: Citation[];
};
type Answer = Turn & { session_id: string };
export default function Assistant(c: Context) {
  const [threads, setThreads] = useState<ChatThread[]>([]),
    [id, setId] = useState(""),
    [turns, setTurns] = useState<Turn[]>([]),
    [input, type] = useState(""),
    [busy, setBusy] = useState(false),
    [draft, setDraft] = useState(""),
    [fresh, setFresh] = useState(""),
    [error, fail] = useState(""),
    [rejected, setRejected] = useState(""),
    [pending, setPending] = useState<{ text: string; key: string }>(),
    [loading, load] = useState(false);
  const bottom = useRef<HTMLDivElement>(null);
  const target = c.events.find(
    (e) => e.id === new URLSearchParams(location.search).get("event"),
  );
  function list() {
    return api<ChatThread[]>("/chat/sessions")
      .then(setThreads)
      .catch((e) => fail(message(e)));
  }
  useEffect(() => {
    list();
  }, []);
  const follow = useCallback(
    () => bottom.current?.scrollIntoView({ block: "nearest" }),
    [],
  );
  useEffect(() => {
    if (turns.length || draft) follow();
  }, [turns, draft, follow]);
  async function rename(key: string, title: string) {
    await api("/chat/sessions/" + key, "PATCH", { title });
    await list();
  }
  async function remove(key: string) {
    await api("/chat/sessions/" + key, "DELETE");
    if (key === id) await switchTo("");
    await list();
  }
  async function switchTo(key: string) {
    setId(key);
    setRejected("");
    fail("");
    setPending(undefined);
    setTurns([]);
    setFresh("");
    setDraft("");
    type("");
    if (!key) return;
    load(true);
    try {
      setTurns(await api<Turn[]>("/chat/sessions/" + key));
    } catch (e) {
      fail(message(e));
    } finally {
      load(false);
    }
  }
  async function send(text: string, key = crypto.randomUUID() as string) {
    if (!text.trim() || busy || loading) return;
    setBusy(true);
    setRejected("");
    fail("");
    setPending(undefined);
    type("");
    setDraft(text);
    try {
      const out = await api<Answer>(
        "/chat",
        "POST",
        { message: text, ...(id ? { session_id: id } : {}) },
        key,
      ).finally(() => setDraft(""));
      setId(out.session_id);
      setFresh(out.run_id);
      setTurns((prev) => [...prev, { ...out, message: text }]);
    } catch (err) {
      if (
        err instanceof ApiError &&
        err.status === 422 &&
        !err.data.session_id
      ) {
        // Avoid putting rejected private details back into the composer.
        setRejected(message(err));
      } else if (err instanceof ApiError && err.data.session_id) {
        setId(err.data.session_id);
        setTurns((prev) => [
          ...prev,
          {
            message: text,
            final_response: err.message,
            run_id: err.data.run_id!,
            request_id: key,
            status: "failed",
            citations: [],
          },
        ]);
        type(text);
      } else {
        setPending({ text, key });
        fail(message(err));
        type(text);
      }
    } finally {
      await Promise.all([list(), c.refresh()]);
      setBusy(false);
    }
  }
  const last = turns.at(-1)?.final_response || "";
  const choices = Array.from(
    last.matchAll(/^(\d+)\. /gm),
    (m) => "Register me for " + m[1],
  );
  const prompts = choices.length
    ? choices
    : [
        "Find an AI workshop this weekend.",
        "Find an AI workshop this weekend and register me only if cancellation is free.",
        "What is the cancellation policy?",
      ];
  return (
    <section className="page">
      <div className="chat">
        <div className="heading">
          <ChatPicker
            threads={threads}
            value={id}
            disabled={busy || loading}
            onSelect={switchTo}
            onRename={rename}
            onDelete={remove}
          />
          <button
            className="chip"
            disabled={busy || loading}
            onClick={() => switchTo("")}
          >
            New chat
          </button>
        </div>
        <div className="orb">
          <Sparkles />
        </div>
        <h2>What’s on your mind?</h2>
        <div className="bubble">
          Hi {c.user?.name.split(" ")[0]}! I can help you discover events, check
          availability or find a policy.
        </div>
        {target && (
          <div className="chips">
            <button
              className="chip"
              disabled={busy}
              onClick={() => send("Check availability for " + target.id)}
            >
              Check availability · {target.title}
            </button>
            <a className="link" href={"/events/" + target.id}>
              View event
            </a>
          </div>
        )}
        <div role="log" aria-live="polite">
          {turns.map((t) => (
            <div key={t.run_id}>
              <div className="bubble me">{t.message}</div>
              <div
                className={"bubble " + (t.status === "failed" ? "failed" : "")}
              >
                {(() => {
                  const sources = t.citations.map((x) => (
                    <small className="mint block" key={x.filename + x.page}>
                      {x.filename} · Page {x.page}
                    </small>
                  ));
                  return t.run_id === fresh && t.status !== "failed" ? (
                    <Reveal text={t.final_response} onGrow={follow}>
                      {sources}
                    </Reveal>
                  ) : (
                    <>
                      {t.final_response}
                      {sources}
                    </>
                  );
                })()}
              </div>
              <small>Run {t.run_id}</small>
            </div>
          ))}
          {busy && draft && (
            <div>
              <div className="bubble me">{draft}</div>
              <Thinking />
            </div>
          )}
          {loading && <p>Loading…</p>}
        </div>
        {rejected && <p role="alert">{rejected}</p>}
        {error && (
          <div role="alert">
            {error}{" "}
            <button
              onClick={() =>
                pending
                  ? send(pending.text, pending.key)
                  : id
                    ? switchTo(id)
                    : list()
              }
            >
              Retry
            </button>
          </div>
        )}
        <div className="chips">
          {prompts.map((p) => (
            <button
              disabled={busy || loading}
              key={p}
              className="chip"
              onClick={() => send(p)}
            >
              {p}
              <ArrowUpRight />
            </button>
          ))}
        </div>
        <form
          className="send"
          onSubmit={(e) => {
            e.preventDefault();
            send(input, pending?.text === input ? pending.key : undefined);
          }}
        >
          <input
            required
            maxLength={5000}
            aria-label="Message"
            placeholder="Ask about events…"
            disabled={busy || loading}
            value={input}
            onChange={(e) => type(e.target.value)}
          />
          <button className="btn" disabled={busy || loading} aria-label="Send">
            <ArrowUp />
          </button>
        </form>
        <p className="text-center mt-4 text-xs" ref={bottom}>
          Event commands and policy search ·{" "}
          <a className="mint" href="/registrations">
            My registrations
          </a>
        </p>
      </div>
    </section>
  );
}
