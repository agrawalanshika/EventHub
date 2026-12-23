import { ArrowUpRight } from "lucide-react";
import { Brand } from "./ui";

const address = process.env.NEXT_PUBLIC_CONTACT_EMAIL?.trim();
const contacts = [
  ["General enquiries", "Hello EventHub"],
  ["Registration support", "Registration help"],
  ["Venue partnerships", "Venue partnership enquiry"],
];
export default function DiscoverFooter({ admin }: { admin: boolean }) {
  return (
    <footer className="discoverFooter" id="contact">
      <div className="footerIntro">
        <Brand />
        <p>
          Find live experiences across India and keep your plans in one place.
        </p>
      </div>
      <div>
        <h3>Explore</h3>
        <a href="/events">Events</a>
        <a href="/venues">Venues</a>
        <a href="/dashboard">Dashboard</a>
      </div>
      <div>
        <h3>Help</h3>
        <a href="#faq">FAQs</a>
        <a href="/ai-assistant">AI Assistant</a>
        <a href="/registrations">My registrations</a>
        {admin && (
          <>
            <a href="/admin/overview">Overview</a>
            <a href="/admin/users">Users</a>
            <a href="/admin/agent-activity">Agent activity</a>
          </>
        )}
      </div>
      <div>
        <h3>Contact us</h3>
        {contacts.map(([label, subject]) => (
          <a
            key={subject}
            href={
              "mailto:" +
              (address || "hello@eventhub.example") +
              "?subject=" +
              encodeURIComponent(subject)
            }
          >
            {label}
            <ArrowUpRight size={15} />
          </a>
        ))}
        {!address && <small>Demo links · Inbox not connected</small>}
      </div>
      <div className="footnote">
        <span>© {new Date().getFullYear()} EventHub</span>
        <a href="#top">Back to top ↑</a>
      </div>
    </footer>
  );
}
