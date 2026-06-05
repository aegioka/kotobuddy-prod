export type Folder = {
  id: string;
  name: string;
  textCount: number;
};

export type SavedText = {
  id: string;
  title: string;
  folderId: string | null;
  createdAt: string;
};
