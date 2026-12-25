"""Populate the local demo database without creating a usable login."""

from datetime import timedelta
from secrets import token_urlsafe

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app import services as s
from app.core.config import zone
from app.db import engine
from app.models import Event, User, Venue
from app.schemas import Category, EventInput, VenueInput

SITES = [
    ("Echo Arena", "Palace Grounds, Bengaluru", 2500),
    ("Bengaluru Tech Park", "Whitefield, Bengaluru", 480),
    ("The Studio", "Indiranagar, Bengaluru", 60),
    ("City Stadium", "Ashok Nagar, Bengaluru", 15000),
    ("Riverfront Stage", "Civil Lines, Delhi", 900),
    ("Lodhi Design House", "Lodhi Road, Delhi", 140),
    ("Cyber Park Forum", "Sector 24, Gurugram", 380),
    ("Studio Nine", "Sector 62, Noida", 70),
    ("Aravali Sports Park", "Sector 15, Faridabad", 800),
    ("Harbour Sessions", "Bandra, Mumbai", 1100),
    ("Mill Loft", "Lower Parel, Mumbai", 90),
    ("Westside Lab", "Baner, Pune", 160),
    ("Deccan Forum", "HITEC City, Hyderabad", 300),
    ("Marina Courtyard", "Mylapore, Chennai", 420),
    ("Eastbank Arts", "Salt Lake, Kolkata", 130),
    ("Pink City Atelier", "C Scheme, Jaipur", 52),
    ("Sabarmati Field", "Navrangpura, Ahmedabad", 640),
    ("Canal House", "Fort Kochi, Kochi", 80),
]
SHOWS: list[tuple[str, Category, int, int, int, int, str]] = [
    (
        "Future of AI Summit",
        "Tech",
        1,
        2,
        9,
        30,
        "A day of practical demos with researchers, engineers and product teams. Explore the next wave of intelligent applications.",
    ),
    (
        "Afterglow Sessions",
        "Music",
        0,
        4,
        19,
        0,
        "A night of electronic music and immersive lighting with emerging artists from across the city.",
    ),
    (
        "AI Workshop",
        "Workshops",
        2,
        0,
        14,
        0,
        "Build your first event assistant with local developers. Bring a laptop and your curiosity.",
    ),
    (
        "Aurora Live",
        "Music",
        0,
        10,
        18,
        30,
        "An open-air soundscape with immersive lighting, live electronic sets and a spectacular stage beneath the stars.",
    ),
    (
        "Design Assembly",
        "Design",
        2,
        12,
        10,
        0,
        "Meet designers and creative directors for portfolio reviews and a practical design sprint.",
    ),
    (
        "Stadium Nights",
        "Sports",
        3,
        14,
        17,
        0,
        "Cheer on local teams under the floodlights at the winter championship.",
    ),
    (
        "Golden Hour Fest",
        "Music",
        0,
        16,
        17,
        30,
        "A sunset concert celebrating live bands and independent music.",
    ),
    (
        "Yamuna Acoustic Evening",
        "Music",
        4,
        3,
        18,
        30,
        "Pull up a cushion for stripped-back folk songs and stories from three Delhi songwriters.",
    ),
    (
        "Type Walk Delhi",
        "Design",
        5,
        8,
        9,
        0,
        "Sketch hand-painted shop signs on a guided walk, then turn one letter into a poster.",
    ),
    (
        "Cloud Builders Meetup",
        "Tech",
        6,
        5,
        11,
        0,
        "Watch two teams scale a web service and bring your own architecture questions for the panel.",
    ),
    (
        "Clay on the Wheel",
        "Workshops",
        7,
        6,
        14,
        0,
        "Learn to centre clay and throw a small bowl. Aprons and materials are provided.",
    ),
    (
        "Aravali Football Cup",
        "Sports",
        8,
        7,
        16,
        0,
        "Catch the five-a-side finals as neighbourhood teams play for the NCR cup.",
    ),
    (
        "Bandra Indie Nights",
        "Music",
        9,
        9,
        19,
        0,
        "Hear new guitar bands from Mumbai and Pune share the stage for a double bill.",
    ),
    (
        "Street Photography Lab",
        "Workshops",
        10,
        11,
        8,
        30,
        "Explore reflections and framing around the old mills. Bring a phone or camera for the photo walk.",
    ),
    (
        "Pune Open Source Day",
        "Tech",
        11,
        13,
        10,
        0,
        "Pair with a maintainer to make your first contribution to a community project.",
    ),
    (
        "Deccan Product Forum",
        "Tech",
        12,
        15,
        11,
        30,
        "Follow the making of a multilingual app from its earliest sketches to a live usability test.",
    ),
    (
        "Courtyard Ragas",
        "Music",
        13,
        17,
        18,
        0,
        "Spend the evening with a violin and mridangam duo exploring the rhythms of Carnatic music.",
    ),
    (
        "Kolkata Print Fair",
        "Design",
        14,
        18,
        12,
        0,
        "Meet independent illustrators, browse small editions and watch a live screen-printing demo.",
    ),
    (
        "Jaipur Block Printing",
        "Workshops",
        15,
        19,
        10,
        0,
        "Layer traditional woodblock motifs on a cotton tote to take home. All tools are supplied.",
    ),
    (
        "Sabarmati Cricket Classic",
        "Sports",
        16,
        20,
        16,
        30,
        "Watch the city league finalists face off in a twilight T20 match.",
    ),
    (
        "Kochi Sketch Club",
        "Design",
        17,
        21,
        8,
        0,
        "Draw the waterfront in ink and watercolour with local artists. Beginners are welcome.",
    ),
    (
        "Delhi Jazz Exchange",
        "Music",
        4,
        22,
        19,
        0,
        "A brass quartet opens the evening before visiting musicians join for an improvised set.",
    ),
    (
        "Mumbai Design Crit",
        "Design",
        10,
        23,
        15,
        0,
        "Bring one piece of work for a small-group critique with editorial and product designers.",
    ),
    (
        "NCR Robotics Lab",
        "Workshops",
        7,
        24,
        10,
        30,
        "Wire a sensor and program a line-following robot in pairs. Kits are provided.",
    ),
    (
        "Pune Data Stories",
        "Tech",
        11,
        25,
        11,
        0,
        "Turn a public dataset into an interactive map with local developers. Bring a laptop.",
    ),
    (
        "Jaipur Textile Circle",
        "Design",
        15,
        26,
        14,
        30,
        "Explore natural dyes and assemble a colour palette with textile designers.",
    ),
    (
        "Monsoon Strings",
        "Music",
        13,
        27,
        18,
        0,
        "Hear a chamber quartet reinterpret Tamil film melodies in the courtyard.",
    ),
    (
        "Sabarmati Football Finals",
        "Sports",
        16,
        28,
        17,
        0,
        "Follow the final two teams of the neighbourhood football league from warm-up to trophy presentation.",
    ),
    (
        "Kochi Zine Studio",
        "Workshops",
        17,
        29,
        10,
        0,
        "Fold, illustrate and bind a pocket travel journal inspired by the old streets of Fort Kochi.",
    ),
    (
        "Hyderabad Mobile Meetup",
        "Tech",
        12,
        30,
        15,
        0,
        "Test accessible mobile prototypes with designers and engineers at a hands-on meetup.",
    ),
    (
        "Kolkata Poster Exchange",
        "Design",
        14,
        31,
        11,
        30,
        "Bring a print to trade and learn how designers build a poster using two inks.",
    ),
    (
        "Bengaluru Rhythm Lab",
        "Music",
        0,
        32,
        19,
        0,
        "A percussion collective layers live hand drums with electronic loops. Join the closing rhythm circle.",
    ),
    (
        "New Year Day Concert",
        "Music",
        9,
        8,
        20,
        0,
        "Start the year with a live set and a guest DJ on the harbour stage.",
    ),
    (
        "Intro to Prompt Engineering",
        "Workshops",
        11,
        9,
        11,
        0,
        "A hands-on session on writing clear prompts, testing them and avoiding common mistakes.",
    ),
    (
        "Winter Street Football League",
        "Sports",
        8,
        10,
        10,
        0,
        "Five-a-side matches for all skill levels, with referees and refreshments provided.",
    ),
    (
        "Delhi Christmas Carnival",
        "Music",
        4,
        1,
        17,
        0,
        "Carols, a live band, hot chocolate and festive stalls by the river. Bring family and friends.",
    ),
    (
        "New Year's Eve Overnight Bash",
        "Music",
        9,
        7,
        19,
        0,
        "Dance through the night with live acts and a DJ, a midnight countdown and breakfast at dawn.",
    ),
]

# Events that run longer than the default two hours.
HOURS = {"New Year's Eve Overnight Bash": 11}


def populate(db):
    db.execute(text("SELECT pg_advisory_xact_lock(42731)"))
    actor = db.scalar(select(User).filter_by(role="ADMIN", active=True))
    temporary = not actor
    if not actor:
        actor = db.scalar(select(User).filter_by(email="catalog@demo.eventhub.invalid"))
        if actor:
            if actor.active or actor.role != "USER" or actor.name != "Demo catalog":
                raise ValueError("Unexpected catalog account")
            # Restored before commit so no login is enabled.
            actor.active = True
            actor.role = "ADMIN"
        else:
            actor = User(
                name="Demo catalog",
                email="catalog@demo.eventhub.invalid",
                password_hash=s.hasher.hash(token_urlsafe(48)),
                role="ADMIN",
                active=True,
            )
            db.add(actor)
            db.flush()
    sites = []
    for name, location, capacity in SITES:
        site = db.scalar(select(Venue).filter_by(name=name, active=True))
        sites.append(
            site
            or s.venue(
                db, actor, VenueInput(name=name, location=location, capacity=capacity)
            )
        )
    current = s.now().astimezone(zone)
    for title, category, site_id, days, hour, minute, description in SHOWS:
        if db.scalar(select(Event).filter_by(title=title)):
            continue
        if not days:
            days = max(0, 5 - current.weekday())
        start = (current + timedelta(days=days)).replace(
            hour=hour, minute=minute, second=0, microsecond=0
        )
        if start <= current:
            start = (current + timedelta(minutes=30)).replace(microsecond=0)
        site = sites[site_id]
        s.schedule(
            db,
            actor,
            EventInput(
                title=title,
                description=description,
                category=category,
                venue_id=site.id,
                capacity=site.capacity,
                date=start.date(),
                time=start.time(),
                starts_at=start,
                ends_at=start + timedelta(hours=HOURS.get(title, 2)),
            ),
        )
    if temporary:
        actor.active = False
        actor.role = "USER"


if __name__ == "__main__":
    if (
        engine.url.host != "127.0.0.1"
        or engine.url.database != "eventhub"
        or engine.url.port != 55482
    ):
        raise SystemExit("Local EventHub database required.")
    with Session(engine) as db, db.begin():
        populate(db)
