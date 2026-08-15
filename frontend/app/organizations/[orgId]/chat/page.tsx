import ChatPanel from "./panel";

export default async function OrganizationChatPage({
  params,
}: Readonly<{ params: Promise<{ orgId: string }> }>) {
  const { orgId } = await params;
  return <ChatPanel organizationId={Number(orgId)} />;
}
