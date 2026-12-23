import { useState } from "react";
import { ArrowUpRight, Plus } from "lucide-react";
import { Context, upcoming } from "./lib";

const steps = [
  [
    "Find your scene",
    "Pick a city, a date and something you love. Narrow it down to a gig near home or plan a workshop around your next trip.",
    "live.jpg",
  ],
  [
    "Save your favourites",
    "Tap the bookmark on an event to keep it on your dashboard. Compare your picks before you commit to a date.",
    "art.jpg",
  ],
  [
    "Reserve your spot",
    "Check the venue and seats left, then register. Open My registrations whenever you need to check your plans or give up a seat.",
    "work.jpg",
  ],
];
const faq = [
  [
    "What can I do with a free account?",
    "Browse the full calendar, save events, register for available seats and manage your plans from any device.",
  ],
  [
    "How do I find events in Delhi NCR?",
    "Choose Delhi NCR in the city filter on Events to see Delhi, Gurugram, Noida and Faridabad together. You can also select each city separately.",
  ],
  [
    "Does saving an event reserve a seat?",
    "A bookmark keeps the event on your dashboard. To claim a seat, open the event, register and check for confirmation in My registrations.",
  ],
  [
    "Can I cancel a registration?",
    "Open My registrations and select the cancellation option for your upcoming event. Check the cancellation policy in the assistant first if you’re unsure about timing.",
  ],
  [
    "Where can I check venue details?",
    "Open an event for its location and start time. The Venues page also shows you which other events are happening there.",
  ],
];
export default function Discover({ user, events }: Context) {
  const [step, setStep] = useState(0);
  const upcomingEvents = events.filter(upcoming);
  return (
    <div className="discover">
      <section className="introSplit">
        <div>
          <div className="eyebrow">About EventHub</div>
          <h2>
            Make room for <span className="mint">something new.</span>
          </h2>
          <p>
            From an indie set in Bandra to a pottery class in Noida, EventHub
            brings local experiences into one calendar. Find a place to go, save
            your shortlist and keep every booking together.
          </p>
          <div className="counts">
            {[
              [upcomingEvents.length, "Upcoming events"],
              [new Set(upcomingEvents.map((e) => e.venue_id)).size, "Venues"],
              [
                new Set(upcomingEvents.map((e) => e.category)).size,
                "Categories",
              ],
            ].map(([n, label]) => (
              <div key={label}>
                <b>{n}</b>
                {label}
              </div>
            ))}
          </div>
        </div>
        <div className="storyPhoto">
          <img loading="lazy" alt="" src="/music.jpg" />
        </div>
      </section>
      <section className="introSplit guide">
        <div className="storyPhoto">
          <img
            key={step}
            alt=""
            loading="lazy"
            src={"/" + steps[Math.max(step, 0)][2]}
          />
        </div>
        <div>
          <div className="eyebrow">How it works</div>
          <h2>From curious to confirmed.</h2>
          {steps.map(([title, text], i) => (
            <div className="storyLine" key={title}>
              <button
                aria-expanded={i === step}
                onClick={() => setStep(i === step ? -1 : i)}
              >
                <small>0{i + 1}</small>
                {title}
                <Plus />
              </button>
              {step === i && <p>{text}</p>}
            </div>
          ))}
        </div>
      </section>
      <section>
        <div className="invitation">
          <div className="eyebrow">Your EventHub</div>
          <h2>
            {user ? "What’s next on your calendar?" : "Got a free weekend?"}
          </h2>
          <p>
            {user
              ? "Revisit your saved picks or explore a new city."
              : "Create a free account to explore the full lineup and save your spot."}
          </p>
          <div className="ctas flex">
            <a className="btn" href={user ? "/events" : "/register"}>
              {user ? "Explore events" : "Create free account"}
              <ArrowUpRight />
            </a>
            <a className="btn ghost" href={user ? "/dashboard" : "/login"}>
              {user ? "Dashboard" : "Log in"}
            </a>
          </div>
        </div>
      </section>
      <section className="introSplit answers" id="faq">
        <div>
          <div className="eyebrow">FAQ</div>
          <h2>Good to know.</h2>
        </div>
        <div>
          {faq.map(([q, a]) => (
            <details className="storyLine" key={q}>
              <summary>
                {q}
                <Plus />
              </summary>
              <p>{a}</p>
            </details>
          ))}
        </div>
      </section>
    </div>
  );
}
