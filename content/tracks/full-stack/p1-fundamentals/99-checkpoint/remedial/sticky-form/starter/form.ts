export interface FormRequest {
  method: string;
  path: string;
  body?: string;
}

export interface FormResponse {
  status: number;
  headers: Record<string, string>;
  body: string;
}

export interface Booking {
  name: string;
  guests: number;
}

export function handle(request: FormRequest, bookings: Booking[]): FormResponse {
  throw new Error("todo handle");
}
