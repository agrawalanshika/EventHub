import { cookies } from "next/headers";
import { redirect, notFound } from "next/navigation";
import { backend, session } from "./server";
import Site from "./Site";
import type { User } from "./lib";
export default async function Screen({
  page,
  id,
}: {
  page: string;
  id?: string;
}) {
  const token = (await cookies()).get(session)?.value;
  let user: User | null = null;
  if (id && !/^[a-f0-9-]{36}$/i.test(id)) notFound();
  if (token) {
    const r = await backend("/auth/me", token);
    if (r.ok) user = await r.json();
    else if (r.status !== 401) throw Error("Cannot verify session");
  }
  const auth = page === "login" || page === "register";
  if (user && auth) redirect("/dashboard");
  if (!user && !auth && page !== "home")
    redirect(
      "/login?next=" + encodeURIComponent(id ? "/events/" + id : "/" + page),
    );
  if (page.startsWith("admin/") && user?.role !== "ADMIN")
    redirect("/dashboard");
  return <Site page={page} id={id} user={user} />;
}
