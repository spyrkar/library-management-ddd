import { apiClient } from "./client";
import type {
  AuthResponse,
  Author,
  Book,
  Category,
  Loan,
  Member,
  Reservation,
} from "../types";

export const authApi = {
  register: (name: string, email: string, password: string) =>
    apiClient.post<AuthResponse>("/api/v1/auth/register", { name, email, password }).then((r) => r.data),
  login: (email: string, password: string) =>
    apiClient.post<AuthResponse>("/api/v1/auth/login", { email, password }).then((r) => r.data),
};

export const memberApi = {
  me: () => apiClient.get<Member>("/api/v1/members/me").then((r) => r.data),
  list: () => apiClient.get<Member[]>("/api/v1/members").then((r) => r.data),
  updateStatus: (memberId: number, status: "ACTIVE" | "SUSPENDED") =>
    apiClient
      .put<Member>(`/api/v1/members/${memberId}/status`, { status })
      .then((r) => r.data),
};

export const catalogApi = {
  listAuthors: () => apiClient.get<Author[]>("/api/v1/authors").then((r) => r.data),
  createAuthor: (name: string, bio?: string) =>
    apiClient.post<Author>("/api/v1/authors", { name, bio }).then((r) => r.data),
  listCategories: () => apiClient.get<Category[]>("/api/v1/categories").then((r) => r.data),
  createCategory: (name: string) =>
    apiClient.post<Category>("/api/v1/categories", { name }).then((r) => r.data),
};

export interface BookSearchParams {
  title?: string;
  author_id?: number;
  category_id?: number;
}

export interface BookPayload {
  title: string;
  isbn: string;
  author_id: number;
  category_id: number;
  total_copies: number;
  description?: string;
  published_year?: number;
}

export const bookApi = {
  list: (params?: BookSearchParams) =>
    apiClient.get<Book[]>("/api/v1/books", { params }).then((r) => r.data),
  get: (bookId: number) => apiClient.get<Book>(`/api/v1/books/${bookId}`).then((r) => r.data),
  create: (payload: BookPayload) =>
    apiClient.post<Book>("/api/v1/books", payload).then((r) => r.data),
  update: (bookId: number, payload: Partial<BookPayload>) =>
    apiClient.put<Book>(`/api/v1/books/${bookId}`, payload).then((r) => r.data),
  remove: (bookId: number) => apiClient.delete(`/api/v1/books/${bookId}`),
};

export const loanApi = {
  borrow: (bookId: number) =>
    apiClient.post<Loan>("/api/v1/loans", { book_id: bookId }).then((r) => r.data),
  return: (loanId: number) =>
    apiClient.post<Loan>(`/api/v1/loans/${loanId}/return`).then((r) => r.data),
  mine: () => apiClient.get<Loan[]>("/api/v1/loans/me").then((r) => r.data),
  all: () => apiClient.get<Loan[]>("/api/v1/loans").then((r) => r.data),
};

export const reservationApi = {
  reserve: (bookId: number) =>
    apiClient.post<Reservation>("/api/v1/reservations", { book_id: bookId }).then((r) => r.data),
  cancel: (reservationId: number) =>
    apiClient.delete<Reservation>(`/api/v1/reservations/${reservationId}`).then((r) => r.data),
  mine: () => apiClient.get<Reservation[]>("/api/v1/reservations/me").then((r) => r.data),
};
