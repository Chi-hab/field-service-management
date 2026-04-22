import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import { LogOut, LayoutDashboard, Wrench, Users, Package } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { logoutThunk, type Role } from "@/store/authSlice";
import { useAppDispatch, useAppSelector } from "@/store/hooks";

type NavItem = { to: string; label: string; icon: React.ComponentType<{ className?: string }>; allow?: Role[] };

const nav: NavItem[] = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/workorders", label: "Work orders", icon: Wrench },
  { to: "/customers", label: "Customers", icon: Users, allow: ["ADMIN", "DISPATCHER"] },
  { to: "/parts", label: "Parts", icon: Package, allow: ["ADMIN", "DISPATCHER", "TECHNICIAN"] },
];

export function Layout() {
  const user = useAppSelector((s) => s.auth.user);
  const dispatch = useAppDispatch();
  const navigate = useNavigate();

  const onLogout = async () => {
    await dispatch(logoutThunk());
    navigate("/login", { replace: true });
  };

  const visibleNav = nav.filter((item) => !item.allow || (user && item.allow.includes(user.role)));

  return (
    <div className="flex min-h-screen">
      <aside className="hidden w-60 flex-col border-r border-border bg-card p-4 md:flex">
        <Link to="/" className="mb-6 flex items-center gap-2 px-2">
          <Wrench className="h-5 w-5 text-primary" />
          <span className="font-semibold">FSM</span>
        </Link>
        <nav className="flex flex-col gap-1">
          {visibleNav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-2 rounded-md px-3 py-2 text-sm transition-colors",
                  isActive ? "bg-primary/10 text-primary" : "hover:bg-muted",
                )
              }
            >
              <item.icon className="h-4 w-4" /> {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto flex flex-col gap-2 border-t border-border pt-4 text-sm">
          <div className="px-2">
            <div className="font-medium truncate">{user?.email}</div>
            <div className="text-muted-foreground">{user?.role}</div>
          </div>
          <Button variant="ghost" size="sm" onClick={onLogout} className="justify-start">
            <LogOut className="mr-2 h-4 w-4" /> Log out
          </Button>
        </div>
      </aside>
      <main className="flex-1 overflow-x-auto p-6">
        <Outlet />
      </main>
    </div>
  );
}
