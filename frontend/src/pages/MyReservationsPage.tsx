import { useEffect, useState } from "react";
import { reservationApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import type { Reservation } from "../types";

export function MyReservationsPage() {
  const [reservations, setReservations] = useState<Reservation[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      setReservations(await reservationApi.mine());
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCancel(reservationId: number) {
    setError(null);
    try {
      await reservationApi.cancel(reservationId);
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (loading) return <p>Loading...</p>;

  return (
    <div>
      <h1>My Reservations</h1>
      {error && <p className="error">{error}</p>}
      <table className="data-table">
        <thead>
          <tr>
            <th>Reservation #</th>
            <th>Book ID</th>
            <th>Reserved on</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {reservations.map((r) => (
            <tr key={r.id}>
              <td>{r.id}</td>
              <td>{r.book_id}</td>
              <td>{new Date(r.reservation_date).toLocaleDateString()}</td>
              <td>
                <span className={`status-badge status-${r.status.toLowerCase()}`}>{r.status}</span>
              </td>
              <td>
                {r.status === "PENDING" && <button onClick={() => handleCancel(r.id)}>Cancel</button>}
              </td>
            </tr>
          ))}
          {reservations.length === 0 && (
            <tr>
              <td colSpan={5}>You have no reservations.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
