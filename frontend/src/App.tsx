import { useEffect } from "react";
import { Route, Routes, useNavigate } from "react-router-dom";

import { Layout } from "@/components/Layout";
import { CustomersPage } from "@/pages/Customers";
import { DashboardPage } from "@/pages/Dashboard";
import { LoginPage } from "@/pages/Login";
import { PartsPage } from "@/pages/Parts";
import { WorkOrderDetailPage } from "@/pages/WorkOrderDetail";
import { WorkOrdersPage } from "@/pages/WorkOrders";
import { ProtectedRoute } from "@/routes/ProtectedRoute";
import { RoleRoute } from "@/routes/RoleRoute";
import { setUser } from "@/store/authSlice";
import { useAppDispatch } from "@/store/hooks";

export default function App() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();

  useEffect(() => {
    const onLogout = () => {
      dispatch(setUser(null));
      navigate("/login", { replace: true });
    };
    window.addEventListener("fsm:auth:logout", onLogout);
    return () => window.removeEventListener("fsm:auth:logout", onLogout);
  }, [dispatch, navigate]);

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route index element={<DashboardPage />} />
          <Route path="workorders" element={<WorkOrdersPage />} />
          <Route path="workorders/:id" element={<WorkOrderDetailPage />} />
          <Route element={<RoleRoute allow={["ADMIN", "DISPATCHER"]} />}>
            <Route path="customers" element={<CustomersPage />} />
          </Route>
          <Route element={<RoleRoute allow={["ADMIN", "DISPATCHER", "TECHNICIAN"]} />}>
            <Route path="parts" element={<PartsPage />} />
          </Route>
        </Route>
      </Route>
    </Routes>
  );
}
