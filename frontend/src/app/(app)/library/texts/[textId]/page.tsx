import { SavedTextStudyView } from "@/features/library/components/saved-text-study-view";

type SavedTextPageProps = {
  params: Promise<{ textId: string }>;
};

export default async function SavedTextPage({ params }: SavedTextPageProps) {
  const { textId } = await params;

  return <SavedTextStudyView textId={textId} />;
}
