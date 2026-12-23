import { useEffect, useRef, useState } from "react";
import {
  Check,
  ChevronDown,
  MessageSquare,
  Pencil,
  Plus,
  Trash2,
  X,
} from "lucide-react";
import { when } from "./lib";

export type ChatThread = {
  session_id: string;
  created_at: string;
  title: string | null;
  custom_title: boolean;
};

type Props = {
  threads: ChatThread[];
  value: string;
  disabled?: boolean;
  onSelect: (id: string) => void;
  onRename: (id: string, title: string) => Promise<void>;
  onDelete: (id: string) => Promise<void>;
};

const label = (t: ChatThread) => t.title || "Untitled chat";

export default function ChatPicker({
  threads,
  value,
  disabled,
  onSelect,
  onRename,
  onDelete,
}: Props) {
  const [open, setOpen] = useState(false),
    [editing, setEditing] = useState(""),
    [draft, setDraft] = useState(""),
    [confirming, setConfirming] = useState(""),
    [working, setWorking] = useState(false),
    [problem, setProblem] = useState("");
  const root = useRef<HTMLDivElement>(null),
    trigger = useRef<HTMLButtonElement>(null);
  const current = threads.find((t) => t.session_id === value);

  function close(refocus = false) {
    setOpen(false);
    setEditing("");
    setConfirming("");
    setProblem("");
    if (refocus) trigger.current?.focus();
  }

  useEffect(() => {
    if (!open) return;
    const outside = (e: PointerEvent) => {
      if (!root.current?.contains(e.target as Node)) close();
    };
    const key = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      if (editing || confirming) {
        setEditing("");
        setConfirming("");
      } else close(true);
    };
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", key);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", key);
    };
  }, [open, editing, confirming]);

  async function run(job: () => Promise<void>) {
    setWorking(true);
    setProblem("");
    try {
      await job();
      setEditing("");
      setConfirming("");
    } catch (e) {
      setProblem(e instanceof Error ? e.message : "Please try again.");
    } finally {
      setWorking(false);
    }
  }

  function save(t: ChatThread) {
    const title = draft.trim();
    if (!title) return setEditing("");
    if (title === label(t)) return setEditing("");
    run(() => onRename(t.session_id, title));
  }

  return (
    <div className="picker" ref={root}>
      <button
        ref={trigger}
        type="button"
        className="picker-trigger"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label="Conversations"
        disabled={disabled}
        onClick={() => (open ? close() : setOpen(true))}
      >
        <MessageSquare aria-hidden />
        <span>{current ? label(current) : "New conversation"}</span>
        <ChevronDown className="picker-caret" aria-hidden />
      </button>
      {open && (
        <div className="picker-menu" role="listbox" aria-label="Conversations">
          <button
            type="button"
            role="option"
            aria-selected={!value}
            className={"picker-new" + (!value ? " active" : "")}
            onClick={() => {
              onSelect("");
              close(true);
            }}
          >
            <Plus aria-hidden /> New conversation
          </button>
          {threads.length > 0 && <p className="picker-label">Recent</p>}
          <ul role="none">
            {threads.map((t) => {
              const id = t.session_id;
              return (
                <li
                  role="none"
                  key={id}
                  className={
                    "picker-row" +
                    (id === value ? " active" : "") +
                    (editing === id || confirming === id ? " busy" : "")
                  }
                >
                  {editing === id ? (
                    <form
                      className="picker-edit"
                      onSubmit={(e) => {
                        e.preventDefault();
                        save(t);
                      }}
                    >
                      <input
                        autoFocus
                        maxLength={60}
                        aria-label="Chat name"
                        value={draft}
                        disabled={working}
                        onFocus={(e) => e.currentTarget.select()}
                        onChange={(e) => setDraft(e.target.value)}
                      />
                      <button
                        disabled={working}
                        aria-label="Save name"
                        title="Save"
                      >
                        <Check />
                      </button>
                      <button
                        type="button"
                        aria-label="Cancel rename"
                        title="Cancel"
                        onClick={() => setEditing("")}
                      >
                        <X />
                      </button>
                    </form>
                  ) : confirming === id ? (
                    <div
                      className="picker-confirm"
                      role="alertdialog"
                      aria-label="Confirm delete"
                    >
                      <span>Delete “{label(t)}”?</span>
                      <button
                        type="button"
                        className="danger"
                        disabled={working}
                        onClick={() => run(() => onDelete(id))}
                      >
                        Delete
                      </button>
                      <button type="button" onClick={() => setConfirming("")}>
                        Keep
                      </button>
                    </div>
                  ) : (
                    <>
                      <button
                        type="button"
                        role="option"
                        aria-selected={id === value}
                        className="picker-main"
                        onClick={() => {
                          onSelect(id);
                          close(true);
                        }}
                      >
                        <strong>{label(t)}</strong>
                        <small>{when(t.created_at)}</small>
                      </button>
                      <span className="picker-actions">
                        <button
                          type="button"
                          aria-label={"Rename " + label(t)}
                          title="Rename"
                          onClick={() => {
                            setConfirming("");
                            setDraft(label(t));
                            setEditing(id);
                          }}
                        >
                          <Pencil />
                        </button>
                        <button
                          type="button"
                          className="danger"
                          aria-label={"Delete " + label(t)}
                          title="Delete"
                          onClick={() => {
                            setEditing("");
                            setConfirming(id);
                          }}
                        >
                          <Trash2 />
                        </button>
                      </span>
                    </>
                  )}
                </li>
              );
            })}
          </ul>
          {threads.length === 0 && (
            <p className="picker-empty">No saved chats yet.</p>
          )}
          {problem && (
            <p className="picker-problem" role="alert">
              {problem}
            </p>
          )}
        </div>
      )}
    </div>
  );
}
