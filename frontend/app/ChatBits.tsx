import { ReactNode, useEffect, useState } from "react";
import { Sparkles } from "lucide-react";

const steps: [number, string][] = [
  [0, "Thinking"],
  [3, "Looking through EventHub"],
  [8, "Putting the answer together"],
  [16, "Still working, the AI service is a little slow"],
];

/** Shown while the assistant is working, so the wait never looks frozen. */
export function Thinking() {
  const [seconds, setSeconds] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(t);
  }, []);
  const label = steps.filter(([from]) => seconds >= from).at(-1)![1];
  return (
    <div className="bubble thinking" role="status" aria-live="polite">
      <Sparkles aria-hidden />
      <span key={label} className="thinking-label">
        {label}
      </span>
      <span className="dots" aria-hidden>
        <i />
        <i />
        <i />
      </span>
    </div>
  );
}

const calm = () =>
  typeof matchMedia !== "undefined" &&
  matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Types the answer out. Click it to skip. Screen readers get the full text at once. */
export function Reveal({
  text,
  onGrow,
  children,
}: {
  text: string;
  onGrow?: () => void;
  children?: ReactNode;
}) {
  const [shown, setShown] = useState(() => (calm() ? text.length : 0));
  const done = shown >= text.length;
  useEffect(() => {
    if (done) return;
    const step = Math.max(2, Math.ceil(text.length / 80));
    const t = setTimeout(() => {
      setShown((n) => Math.min(text.length, n + step));
      onGrow?.();
    }, 20);
    return () => clearTimeout(t);
  }, [shown, done, text, onGrow]);
  return (
    <>
      <span className="sr-only">{text}</span>
      <span aria-hidden onClick={() => setShown(text.length)}>
        {text.slice(0, shown)}
        {!done && <span className="caret" />}
      </span>
      {done && children}
    </>
  );
}
