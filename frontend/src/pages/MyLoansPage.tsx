import { useEffect, useState } from "react";
import { loanApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import type { Loan } from "../types";

export function MyLoansPage() {
  const [loans, setLoans] = useState<Loan[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      setLoans(await loanApi.mine());
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleReturn(loanId: number) {
    setError(null);
    try {
      await loanApi.return(loanId);
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (loading) return <p>Loading...</p>;

  return (
    <div>
      <h1>My Loans</h1>
      {error && <p className="error">{error}</p>}
      <table className="data-table">
        <thead>
          <tr>
            <th>Loan #</th>
            <th>Loan date</th>
            <th>Due date</th>
            <th>Return date</th>
            <th>Status</th>
            <th>Fine</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {loans.map((loan) => (
            <tr key={loan.id}>
              <td>{loan.id}</td>
              <td>{new Date(loan.loan_date).toLocaleDateString()}</td>
              <td>{new Date(loan.due_date).toLocaleDateString()}</td>
              <td>{loan.return_date ? new Date(loan.return_date).toLocaleDateString() : "-"}</td>
              <td>
                <span className={`status-badge status-${loan.status.toLowerCase()}`}>
                  {loan.status}
                </span>
              </td>
              <td>{loan.fine > 0 ? `€${loan.fine.toFixed(2)}` : "-"}</td>
              <td>
                {loan.status !== "RETURNED" && (
                  <button onClick={() => handleReturn(loan.id)}>Return</button>
                )}
              </td>
            </tr>
          ))}
          {loans.length === 0 && (
            <tr>
              <td colSpan={7}>You have no loans yet.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
