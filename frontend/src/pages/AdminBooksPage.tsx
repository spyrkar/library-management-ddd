import { useEffect, useState } from "react";
import { bookApi, catalogApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import type { Author, Book, Category } from "../types";

export function AdminBooksPage() {
  const [books, setBooks] = useState<Book[]>([]);
  const [authors, setAuthors] = useState<Author[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const [newAuthorName, setNewAuthorName] = useState("");
  const [newCategoryName, setNewCategoryName] = useState("");

  const [bookForm, setBookForm] = useState({
    title: "",
    isbn: "",
    author_id: "",
    category_id: "",
    total_copies: "1",
    published_year: "",
    description: "",
  });

  async function loadAll() {
    const [b, a, c] = await Promise.all([
      bookApi.list(),
      catalogApi.listAuthors(),
      catalogApi.listCategories(),
    ]);
    setBooks(b);
    setAuthors(a);
    setCategories(c);
  }

  useEffect(() => {
    loadAll().catch((err) => setError(extractErrorMessage(err)));
  }, []);

  async function handleCreateAuthor() {
    if (!newAuthorName.trim()) return;
    try {
      await catalogApi.createAuthor(newAuthorName.trim());
      setNewAuthorName("");
      await loadAll();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleCreateCategory() {
    if (!newCategoryName.trim()) return;
    try {
      await catalogApi.createCategory(newCategoryName.trim());
      setNewCategoryName("");
      await loadAll();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleCreateBook(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setMessage(null);
    try {
      await bookApi.create({
        title: bookForm.title,
        isbn: bookForm.isbn,
        author_id: Number(bookForm.author_id),
        category_id: Number(bookForm.category_id),
        total_copies: Number(bookForm.total_copies) || 1,
        published_year: bookForm.published_year ? Number(bookForm.published_year) : undefined,
        description: bookForm.description || undefined,
      });
      setMessage("Book created.");
      setBookForm({
        title: "",
        isbn: "",
        author_id: "",
        category_id: "",
        total_copies: "1",
        published_year: "",
        description: "",
      });
      await loadAll();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  async function handleDelete(bookId: number) {
    setError(null);
    try {
      await bookApi.remove(bookId);
      await loadAll();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  return (
    <div>
      <h1>Manage Books</h1>
      {error && <p className="error">{error}</p>}
      {message && <p className="success">{message}</p>}

      <div className="admin-grid">
        <div className="card">
          <h2>Quick add</h2>
          <div className="inline-form">
            <input
              placeholder="New author name"
              value={newAuthorName}
              onChange={(e) => setNewAuthorName(e.target.value)}
            />
            <button onClick={handleCreateAuthor}>Add author</button>
          </div>
          <div className="inline-form">
            <input
              placeholder="New category name"
              value={newCategoryName}
              onChange={(e) => setNewCategoryName(e.target.value)}
            />
            <button onClick={handleCreateCategory}>Add category</button>
          </div>
        </div>

        <div className="card">
          <h2>Add book</h2>
          <form onSubmit={handleCreateBook} className="stacked-form">
            <label>
              Title
              <input
                value={bookForm.title}
                onChange={(e) => setBookForm({ ...bookForm, title: e.target.value })}
                required
              />
            </label>
            <label>
              ISBN
              <input
                value={bookForm.isbn}
                onChange={(e) => setBookForm({ ...bookForm, isbn: e.target.value })}
                required
              />
            </label>
            <label>
              Author
              <select
                value={bookForm.author_id}
                onChange={(e) => setBookForm({ ...bookForm, author_id: e.target.value })}
                required
              >
                <option value="">Select author</option>
                {authors.map((a) => (
                  <option key={a.id} value={a.id}>
                    {a.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Category
              <select
                value={bookForm.category_id}
                onChange={(e) => setBookForm({ ...bookForm, category_id: e.target.value })}
                required
              >
                <option value="">Select category</option>
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Total copies
              <input
                type="number"
                min={1}
                value={bookForm.total_copies}
                onChange={(e) => setBookForm({ ...bookForm, total_copies: e.target.value })}
              />
            </label>
            <label>
              Published year
              <input
                type="number"
                value={bookForm.published_year}
                onChange={(e) => setBookForm({ ...bookForm, published_year: e.target.value })}
              />
            </label>
            <label>
              Description
              <textarea
                value={bookForm.description}
                onChange={(e) => setBookForm({ ...bookForm, description: e.target.value })}
              />
            </label>
            <button type="submit">Create book</button>
          </form>
        </div>
      </div>

      <h2>All books</h2>
      <table className="data-table">
        <thead>
          <tr>
            <th>Title</th>
            <th>Author</th>
            <th>Category</th>
            <th>Copies</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {books.map((b) => (
            <tr key={b.id}>
              <td>{b.title}</td>
              <td>{b.author_name}</td>
              <td>{b.category_name}</td>
              <td>
                {b.available_copies}/{b.total_copies}
              </td>
              <td>
                <button onClick={() => handleDelete(b.id)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
