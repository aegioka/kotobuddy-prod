import { ReaderSessionView } from "@/features/reader/components/reader-session-view";

type ReaderSessionPageProps = {
  params: Promise<{ sessionId: string }>;
};

export default async function ReaderSessionPage({
  params,
}: ReaderSessionPageProps) {
  const { sessionId } = await params;

  return <ReaderSessionView sessionId={sessionId} />;
}
