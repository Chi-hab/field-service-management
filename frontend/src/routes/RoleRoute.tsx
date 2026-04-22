import { Navigate, Outlet } from "react-router-dom";

import type { Role } from "@/store/authSlice";
import { useAppSelector } from "@/store/hooks";

interface RoleRouteProps {
  allow: Role[];
}

export function RoleRoute({ allow }: RoleRouteProps) {
  const user = useAppSelector((s) => s.auth.user);
  if (!user) return <Navigate to="/login" replace />;
  if (!allow.includes(user.role)) return <Navigate to="/" replace />;
  return <Outlet />;
}
