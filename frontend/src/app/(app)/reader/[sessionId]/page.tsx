type ReaderSessionPageProps = {
  params: Promise<{ sessionId: string }>;
};

export default async function ReaderSessionPage({
  params,
}: ReaderSessionPageProps) {
  const { sessionId } = await params;

  return (
    <main style={{ padding: "2rem" }}>
      <h1>Reader session</h1>
      <p style={{ color: "var(--ink-secondary)" }}>
        Session ID: {sessionId}
      </p>
    </main>
  );
}
