import Screen from "@/app/Screen";
export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  return <Screen page="events/[id]" id={(await params).id} />;
}
