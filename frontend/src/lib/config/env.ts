function getRequiredEnv(name: string): string {
  const value = process.env[name];

  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }

  return value;
}

export const env = {
  appUrl: getRequiredEnv("NEXT_PUBLIC_APP_URL"),
  apiBaseUrl: getRequiredEnv("NEXT_PUBLIC_API_BASE_URL"),
};
