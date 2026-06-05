type SavedTextPageProps = {
  params: Promise<{ textId: string }>;
};

export default async function SavedTextPage({ params }: SavedTextPageProps) {
  const { textId } = await params;

  return (
    <main style={{ padding: "2rem" }}>
      <h1>Saved text</h1>
      <p style={{ color: "var(--ink-secondary)" }}>{textId}</p>
    </main>
  );
}
