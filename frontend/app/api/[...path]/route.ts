import { NextRequest, NextResponse } from "next/server";
import { backend, session } from "@/app/server";
async function handle(
  req: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const parts = (await params).path;
  if (parts.some((p) => !/^[-a-zA-Z0-9_]+$/.test(p)))
    return NextResponse.json({ message: "Invalid route" }, { status: 400 });
  const path = "/" + parts.join("/"),
    method = req.method;
  if (
    method !== "GET" &&
    (!req.headers.get("origin") ||
      new URL(req.headers.get("origin")!).host !== req.headers.get("host") ||
      req.headers.get("x-eventhub") !== "web")
  )
    return NextResponse.json({ message: "Invalid origin" }, { status: 403 });
  if (path === "/logout" && method === "POST") {
    const r = NextResponse.json({ ok: true });
    r.cookies.delete(session);
    return r;
  }
  const token = req.cookies.get(session)?.value;
  try {
    const rid = req.headers.get("x-request-id");
    const res = await backend(path + req.nextUrl.search, token, {
      method,
      body: method === "GET" ? undefined : await req.text(),
      headers: rid ? { "X-Request-ID": rid } : {},
    });
    const data = await res.json();
    const login = path === "/auth/login" && res.ok;
    const response = NextResponse.json(login ? { ok: true } : data, {
      status: res.status,
      headers: {
        "Cache-Control": "no-store",
        "X-Request-ID": res.headers.get("x-request-id") || "",
      },
    });
    if (login)
      response.cookies.set(session, data.access_token, {
        httpOnly: true,
        secure: req.nextUrl.protocol === "https:",
        sameSite: "lax",
        path: "/",
        maxAge: 3600,
      });
    else if (res.status === 401) response.cookies.delete(session);
    return response;
  } catch {
    return NextResponse.json(
      { message: "Event service unavailable. Please retry." },
      { status: 503 },
    );
  }
}
export {
  handle as GET,
  handle as POST,
  handle as PUT,
  handle as PATCH,
  handle as DELETE,
};
