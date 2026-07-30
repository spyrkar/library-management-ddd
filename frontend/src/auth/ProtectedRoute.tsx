import type { ReactNode } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "./AuthContext";
import type { MemberRole } from "../types";

export function ProtectedRoute({
  children,
  requiredRole,
}: {
  children: ReactNode;
  requiredRole?: MemberRole;
}) {
  const { token, member, isLoading } = useAuth();

  if (isLoading) return null;
  if (!token || !member) return <Navigate to="/login" replace />;
  if (requiredRole && member.role !== requiredRole) return <Navigate to="/" replace />;

  return <>{children}</>;
}
