export type MemberRole = "ADMIN" | "MEMBER";
export type MemberStatus = "ACTIVE" | "SUSPENDED";
export type LoanStatus = "ACTIVE" | "RETURNED" | "OVERDUE";
export type ReservationStatus = "PENDING" | "FULFILLED" | "CANCELLED";

export interface Member {
  id: number;
  name: string;
  email: string;
  role: MemberRole;
  status: MemberStatus;
  membership_date: string;
}

export interface Author {
  id: number;
  name: string;
  bio?: string | null;
}

export interface Category {
  id: number;
  name: string;
}

export interface Book {
  id: number;
  title: string;
  isbn: string;
  author_id: number;
  author_name: string | null;
  category_id: number;
  category_name: string | null;
  total_copies: number;
  available_copies: number;
  description?: string | null;
  published_year?: number | null;
}

export interface Loan {
  id: number;
  member_id: number;
  book_copy_id: number;
  loan_date: string;
  due_date: string;
  return_date: string | null;
  status: LoanStatus;
  fine: number;
}

export interface Reservation {
  id: number;
  member_id: number;
  book_id: number;
  reservation_date: string;
  status: ReservationStatus;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  member: Member;
}
