import { useEffect, useState } from "react";
import { bookApi, loanApi, reservationApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import { useAuth } from "../auth/AuthContext";
import type { Book } from "../types";

export function BooksPage() {
  const { member } = useAuth();
  const [books, setBooks] = useState<Book[]>([]);
  const [search, setSearch] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  async function loadBooks(title?: string) {
    setLoading(true);
    try {
      const data = await bookApi.list(title ? { title } : undefined);
      setBooks(data);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadBooks();
  }, []);

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    await loadBooks(search || undefined);
  }

  async function handleBorrow(bookId: number) {
    setMessage(null);
    setError(null);
    try {
      await loanApi.borrow(bookId);
      setMessage("Book borrowed successfully — see 'My Loans'.");
      await loadBooks(search || undefined);
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleReserve(bookId: number) {
    setMessage(null);
    setError(null);
    try {
      await reservationApi.reserve(bookId);
      setMessage("Book reserved — you'll get it automatically when a copy is returned.");
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  return (
    <div>
      <h1>Book Catalog</h1>
      <form onSubmit={handleSearch} className="search-bar">
        <input
          placeholder="Search by title..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <button type="submit">Search</button>
      </form>

      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}

      {loading ? (
        <p>Loading...</p>
      ) : (
        <div className="book-grid">
          {books.map((book) => (
            <div key={book.id} className="card book-card">
              <h3>{book.title}</h3>
              <p className="muted">
                {book.author_name} · {book.category_name} {book.published_year ? `· ${book.published_year}` : ""}
              </p>
              <p>{book.description}</p>
              <p>
                <strong>{book.available_copies}</strong> / {book.total_copies} available
              </p>
              {member && member.role === "MEMBER" && (
                <div className="card-actions">
                  <button disabled={book.available_copies < 1} onClick={() => handleBorrow(book.id)}>
                    Borrow
                  </button>
                  <button
                    disabled={book.available_copies > 0}
                    onClick={() => handleReserve(book.id)}
                  >
                    Reserve
                  </button>
                </div>
              )}
            </div>
          ))}
          {books.length === 0 && <p>No books found.</p>}
        </div>
      )}
    </div>
  );
}
