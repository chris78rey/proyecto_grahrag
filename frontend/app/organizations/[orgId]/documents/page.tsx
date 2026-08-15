import DocumentsPanel from "./panel";

export default async function OrganizationDocumentsPage({
  params,
}: Readonly<{ params: Promise<{ orgId: string }> }>) {
  const { orgId } = await params;
  return <DocumentsPanel organizationId={Number(orgId)} />;
}
