type FolderPageProps = {
  params: Promise<{ folderId: string }>;
};

export default async function FolderPage({ params }: FolderPageProps) {
  const { folderId } = await params;

  return (
    <main style={{ padding: "2rem" }}>
      <h1>Folder</h1>
      <p style={{ color: "var(--ink-secondary)" }}>{folderId}</p>
    </main>
  );
}
