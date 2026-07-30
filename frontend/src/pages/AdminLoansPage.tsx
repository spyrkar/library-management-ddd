import { useEffect, useState } from "react";
import { loanApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import type { Loan } from "../types";

export function AdminLoansPage() {
  const [loans, setLoans] = useState<Loan[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loanApi
      .all()
      .then(setLoans)
      .catch((err) => setError(extractErrorMessage(err)))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Loading...</p>;

  return (
    <div>
      <h1>All Loans</h1>
      {error && <p className="error">{error}</p>}
      <table className="data-table">
        <thead>
          <tr>
            <th>Loan #</th>
            <th>Member ID</th>
            <th>Copy ID</th>
            <th>Loan date</th>
            <th>Due date</th>
            <th>Status</th>
            <th>Fine</th>
          </tr>
        </thead>
        <tbody>
          {loans.map((loan) => (
            <tr key={loan.id}>
              <td>{loan.id}</td>
              <td>{loan.member_id}</td>
              <td>{loan.book_copy_id}</td>
              <td>{new Date(loan.loan_date).toLocaleDateString()}</td>
              <td>{new Date(loan.due_date).toLocaleDateString()}</td>
              <td>
                <span className={`status-badge status-${loan.status.toLowerCase()}`}>
                  {loan.status}
                </span>
              </td>
              <td>{loan.fine > 0 ? `€${loan.fine.toFixed(2)}` : "-"}</td>
            </tr>
          ))}
          {loans.length === 0 && (
            <tr>
              <td colSpan={7}>No loans yet.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
