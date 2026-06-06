import { FolderDetailView } from "@/features/library/components/folder-detail-view";

type FolderPageProps = {
  params: Promise<{ folderId: string }>;
};

export default async function FolderPage({ params }: FolderPageProps) {
  const { folderId } = await params;

  return <FolderDetailView folderId={folderId} />;
}
