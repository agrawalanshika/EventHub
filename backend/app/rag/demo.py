"""Reproducible demonstration documents. No official policies are included."""

from pathlib import Path
from textwrap import wrap

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[2] / "documents"
PAGES = {
    "event_policy.pdf": [
        (
            "Organizing an event",
            "Only an administrator can create, edit or cancel an event. Each listing needs a title, description, venue, capacity, local timezone and start and end times.",
        ),
        (
            "Changing the schedule",
            "Organizers must review the proposed date and time before confirming a schedule change. An event must start in the future and end after it starts.",
        ),
    ],
    "registration_policy.pdf": [
        (
            "Signing up for a workshop",
            "Sign in to register for a workshop before it starts. Each participant may reserve one seat per event. Duplicate registrations are rejected.",
        ),
        (
            "Full workshops",
            "Registration closes when all seats are taken. There is no waiting list. Check the event again later to see if a seat has opened.",
        ),
    ],
    "cancellation_policy.pdf": [
        (
            "Cancellation fees and deadlines",
            "Participants can cancel their registration free of charge before the event starts. There is no cancellation fee. After the start time, participants cannot cancel their seat.",
        ),
        (
            "Organizer cancellations",
            "When an organizer cancels the entire event, all confirmed registrations are marked as cancelled by the organizer. The reserved venue slot is released.",
        ),
    ],
    "venue_policy.pdf": [
        (
            "Room capacity and safety",
            "The number of seats for an event must not exceed the venue's capacity. A room cannot be made smaller than the capacity promised for an upcoming event.",
        ),
        (
            "Room booking conflicts",
            "Two events cannot use the same venue at overlapping times. Back-to-back bookings are allowed when the second event starts exactly as the first ends.",
        ),
    ],
    "attendance_policy.pdf": [
        (
            "Attendance and check-in",
            "To record attendance, arrive at the check-in desk ten minutes before the start. Show the organizer your registration confirmation and a photo ID.",
        ),
        (
            "Late arrivals",
            "Late attendees should speak to the check-in coordinator. Joining after the session begins depends on the organizer's approval.",
        ),
    ],
    "faq.pdf": [
        (
            "Frequently asked questions: finding a booking",
            "Where can I find my bookings? Open My Registrations to see your booking history and registration status. Each entry includes a registration ID.",
        ),
        (
            "Frequently asked questions: account help",
            "How do I change my email address? Open your profile and save the new email address. Use a unique address that is not already linked to another account.",
        ),
    ],
}


def generate(folder=ROOT / "demo"):
    folder.mkdir(parents=True, exist_ok=True)
    for filename, pages in PAGES.items():
        pdf = Canvas(str(folder / filename), pagesize=A4, invariant=1)
        pdf.setTitle("EventHub demonstration / " + filename)
        pdf.setAuthor("EventHub")
        for number, (title, body) in enumerate(pages, 1):
            pdf.setFillColorRGB(0.04, 0.15, 0.24)
            pdf.rect(0, 670, 596, 172, fill=1, stroke=0)
            pdf.setFillColorRGB(0.43, 0.94, 0.8)
            pdf.setFont("Helvetica-Bold", 11)
            pdf.drawString(46, 787, "EVENTHUB     /     DEMONSTRATION ONLY")
            pdf.setFillColorRGB(1, 1, 1)
            pdf.setFont("Helvetica-Bold", 18)
            pdf.drawString(46, 716, title)
            pdf.setFillColorRGB(0.08, 0.18, 0.26)
            pdf.setFont("Helvetica", 14)
            for i, line in enumerate(wrap(body, 68)):
                pdf.drawString(46, 612 - i * 24, line)
            pdf.setFont("Helvetica", 10)
            pdf.drawString(
                46,
                52,
                f"Sample content for testing only     /     {filename}     /     {number}",
            )
            pdf.showPage()
        pdf.save()
