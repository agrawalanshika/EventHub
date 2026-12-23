# EventHub web app

The Next.js App Router serves the public landing page and ten application routes. Components use React, TypeScript and Tailwind with local Manrope and Space Grotesk fonts. The aurora artwork is stored in public/hero.png. The accompanying event photographs are stored locally, so normal browsing does not require an image service.

## Run locally

Use Node.js 24 and npm. Start PostgreSQL and FastAPI using the [backend setup](../backend/README.md). In a second terminal, from frontend, run

    npm ci
    npm run build
    npm start -- -H 127.0.0.1 -p 3000

Visit [EventHub](http://127.0.0.1:3000). For development, use npm run dev instead of the build and start commands. Leave API_BASE_URL unset for the default http://127.0.0.1:8000/api. Override it in frontend/.env.local when the backend is elsewhere. Keep credentials out of the frontend.

The local demonstration catalog contains fictional events and venues. Run the following from backend to add missing demo listings. The full catalog covers 32 events at 18 venues in 13 cities. For city filters, enter venue locations as neighbourhood, city.

    uv run python -m app.catalog

The catalog uses an inactive organizer record when there is no administrator. It creates no usable login. Sign up on the website to participate. Click your first name in the top bar to edit your profile or log out. For administrator access run the following from backend and choose an unused email and a private password.

    uv run python -m app.cli bootstrap

Public signup creates a participant. The server verifies the account and its current role on page requests. Browser requests use a same-origin API handler with an HTTP-only session cookie. Login expires after one hour. Only the discovery feed is public. The assistant supports event commands and indexed policy questions without a generative model. See [examples](../backend/README.md#policy-aware-chat).

## Verification

Run npm run typecheck and npm run build in frontend. With Chrome installed and the database running, run the following in backend.

    uv run python -m app.browser_test

The runner creates a fresh, uniquely named database on the isolated test service, migrates it, loads fixtures and launches Playwright against ports 3191 and 8191. It removes that temporary database on exit. No default admin password is shipped. The workflow requires the MiniLM files from backend setup.

## Assets

The local font licenses are bundled in public. Photo sources on Unsplash include the [conference](https://images.unsplash.com/photo-1540575467063-178a50c2df87), [workshop](https://images.unsplash.com/photo-1517245386807-bb43f82c33c4), [design event](https://images.unsplash.com/photo-1531058020387-3be344556be6), [stadium](https://images.unsplash.com/photo-1471295253337-3ceaaedca402), [festival](https://images.unsplash.com/photo-1470229722913-7c0e2dbbafd3) and [concert](https://images.unsplash.com/photo-1506157786151-b8491531f063).


Venue images are illustrative. Unsplash sources by venue

- [Echo Arena](https://images.unsplash.com/photo-1492684223066-81342ee5ff30)
- [Bengaluru Tech Park](https://images.unsplash.com/photo-1486406146926-c627a92ad1ab)
- [The Studio](https://images.unsplash.com/photo-1514320291840-2e0a9bf2a9ae)
- [City Stadium](https://images.unsplash.com/photo-1522778119026-d647f0596c20)
- [Riverfront Stage](https://images.unsplash.com/photo-1459749411175-04bf5292ceea)
- [Lodhi Design House](https://images.unsplash.com/photo-1497366754035-f200968a6e72)
- [Cyber Park Forum](https://images.unsplash.com/photo-1511578314322-379afb476865)
- [Studio Nine](https://images.unsplash.com/photo-1497366811353-6870744d04b2)
- [Aravali Sports Park](https://images.unsplash.com/photo-1574629810360-7efbbe195018)
- [Harbour Sessions](https://images.unsplash.com/photo-1501386761578-eac5c94b800a)
- [Mill Loft](https://images.unsplash.com/photo-1497366858526-0766cadbe8fa)
- [Westside Lab](https://images.unsplash.com/photo-1497366216548-37526070297c)
- [Deccan Forum](https://images.unsplash.com/photo-1519167758481-83f550bb49b3)
- [Marina Courtyard](https://images.unsplash.com/photo-1519225421980-715cb0215aed)
- [Eastbank Arts](https://images.unsplash.com/photo-1577083552431-6e5fd01aa342)
- [Pink City Atelier](https://images.unsplash.com/photo-1513364776144-60967b0f800f)
- [Sabarmati Field](https://images.unsplash.com/photo-1531415074968-036ba1b575da)

## Contact links

Set NEXT_PUBLIC_CONTACT_EMAIL in frontend/.env.local to a monitored public inbox and rebuild. The three Discover links open email drafts with distinct subjects. The default .example address is for demonstration only.

## Event cover photography

Illustrative Unsplash photos by event

- [Future of AI Summit](https://images.unsplash.com/photo-1531058020387-3be344556be6)
- [Afterglow Sessions](https://images.unsplash.com/photo-1470225620780-dba8ba36b745)
- [AI Workshop](https://images.unsplash.com/photo-1519389950473-47ba0277781c)
- [Aurora Live](https://images.unsplash.com/photo-1514525253161-7a46d19cd819)
- [Design Assembly](https://images.unsplash.com/photo-1561070791-2526d30994b5)
- [Stadium Nights](https://images.unsplash.com/photo-1431324155629-1a6deb1dec8d)
- [Golden Hour Fest](https://images.unsplash.com/photo-1501281668745-f7f57925c3b4)
- [Yamuna Acoustic Evening](https://images.unsplash.com/photo-1510915361894-db8b60106cb1)
- [Type Walk Delhi](https://images.unsplash.com/photo-1517842645767-c639042777db)
- [Cloud Builders Meetup](https://images.unsplash.com/photo-1451187580459-43490279c0fa)
- [Clay on the Wheel](https://images.unsplash.com/photo-1493106641515-6b5631de4bb9)
- [Aravali Football Cup](https://images.unsplash.com/photo-1552318965-6e6be7484ada)
- [Bandra Indie Nights](https://images.unsplash.com/photo-1498038432885-c6f3f1b912ee)
- [Street Photography Lab](https://images.unsplash.com/photo-1452587925148-ce544e77e70d)
- [Pune Open Source Day](https://images.unsplash.com/photo-1555066931-4365d14bab8c)
- [Deccan Product Forum](https://images.unsplash.com/photo-1552664730-d307ca884978)
- [Courtyard Ragas](https://images.unsplash.com/photo-1465847899084-d164df4dedc6)
- [Kolkata Print Fair](https://images.unsplash.com/photo-1495446815901-a7297e633e8d)
- [Jaipur Block Printing](https://images.unsplash.com/photo-1452860606245-08befc0ff44b)
- [Sabarmati Cricket Classic](https://images.unsplash.com/photo-1540747913346-19e32dc3e97e)
- [Kochi Sketch Club](https://images.unsplash.com/photo-1523726491678-bf852e717f6a)
- [Delhi Jazz Exchange](https://images.unsplash.com/photo-1415201364774-f6f0bb35f28f)
- [Mumbai Design Crit](https://images.unsplash.com/photo-1558655146-d09347e92766)
- [NCR Robotics Lab](https://images.unsplash.com/photo-1485827404703-89b55fcc595e)
- [Pune Data Stories](https://images.unsplash.com/photo-1551288049-bebda4e38f71)
- [Jaipur Textile Circle](https://images.unsplash.com/photo-1460661419201-fd4cecdf8a8b)
- [Monsoon Strings](https://images.unsplash.com/photo-1460036521480-ff49c08c2781)
- [Sabarmati Football Finals](https://images.unsplash.com/photo-1517466787929-bc90951d0974)
- [Kochi Zine Studio](https://images.unsplash.com/photo-1455390582262-044cdead277a)
- [Hyderabad Mobile Meetup](https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c)
- [Kolkata Poster Exchange](https://images.unsplash.com/photo-1513519245088-0e12902e5a38)
- [Bengaluru Rhythm Lab](https://images.unsplash.com/photo-1519892300165-cb5542fb47c7)
