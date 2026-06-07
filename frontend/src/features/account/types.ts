export type AccountSettings = {
  id: string;
  email: string;
  displayName: string | null;
  hasPasswordLogin: boolean;
  authProviders: string[];
  createdAt: string;
};
