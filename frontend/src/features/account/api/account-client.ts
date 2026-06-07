import { httpClient } from "@/lib/api-client/http-client";

import type { AccountSettings } from "@/features/account/types";

export function getAccountSettings() {
  return httpClient<AccountSettings>("/me/settings");
}
