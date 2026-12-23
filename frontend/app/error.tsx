"use client";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <section className="page">
      <h2>Couldn’t reach EventHub</h2>
      <p>Check the API connection and retry.</p>
      <button className="btn" onClick={reset}>
        Retry
      </button>
    </section>
  );
}
