export type ApiErrorPayload = {
  code: string;
  message: string;
  details?: Record<string, unknown> | null;
};

export class ApiClientError extends Error {
  readonly code: string;
  readonly details: Record<string, unknown> | null | undefined;
  readonly status: number;

  constructor({
    code,
    message,
    details,
    status,
  }: ApiErrorPayload & { status: number }) {
    super(message);
    this.code = code;
    this.details = details;
    this.status = status;
  }
}

export function isApiErrorPayload(value: unknown): value is ApiErrorPayload {
  if (!value || typeof value !== "object") {
    return false;
  }

  return "code" in value && "message" in value;
}
