import { useEffect, useState } from "react";
import { memberApi } from "../api/endpoints";
import { extractErrorMessage } from "../api/client";
import type { Member } from "../types";

export function AdminMembersPage() {
  const [members, setMembers] = useState<Member[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  async function load() {
    setLoading(true);
    try {
      setMembers(await memberApi.list());
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function toggleStatus(member: Member) {
    setError(null);
    const newStatus = member.status === "ACTIVE" ? "SUSPENDED" : "ACTIVE";
    try {
      await memberApi.updateStatus(member.id, newStatus);
      await load();
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  }

  if (loading) return <p>Loading...</p>;

  return (
    <div>
      <h1>Manage Members</h1>
      {error && <p className="error">{error}</p>}
      <table className="data-table">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Role</th>
            <th>Status</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {members.map((m) => (
            <tr key={m.id}>
              <td>{m.name}</td>
              <td>{m.email}</td>
              <td>{m.role}</td>
              <td>
                <span className={`status-badge status-${m.status.toLowerCase()}`}>{m.status}</span>
              </td>
              <td>
                {m.role !== "ADMIN" && (
                  <button onClick={() => toggleStatus(m)}>
                    {m.status === "ACTIVE" ? "Suspend" : "Activate"}
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
