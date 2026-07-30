import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function Navbar() {
  const { member, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="navbar">
      <div className="navbar-brand">📚 Library</div>
      <div className="navbar-links">
        <NavLink to="/" end>
          Catalog
        </NavLink>
        {member && (
          <>
            <NavLink to="/my-loans">My Loans</NavLink>
            <NavLink to="/my-reservations">My Reservations</NavLink>
          </>
        )}
        {member?.role === "ADMIN" && (
          <>
            <NavLink to="/admin/books">Manage Books</NavLink>
            <NavLink to="/admin/members">Manage Members</NavLink>
            <NavLink to="/admin/loans">All Loans</NavLink>
          </>
        )}
      </div>
      <div className="navbar-user">
        {member ? (
          <>
            <span>
              {member.name} <em>({member.role})</em>
            </span>
            <button onClick={handleLogout}>Log out</button>
          </>
        ) : (
          <>
            <NavLink to="/login">Log in</NavLink>
            <NavLink to="/register">Register</NavLink>
          </>
        )}
      </div>
    </nav>
  );
}
