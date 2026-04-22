import { useQuery } from "@tanstack/react-query";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useAppSelector } from "@/store/hooks";

interface Paginated<T> { count: number; results: T[] }

interface WorkOrder { id: string; number: string; status: string; priority: string; customer_name: string }

export function DashboardPage() {
  const user = useAppSelector((s) => s.auth.user);

  const { data: workorders } = useQuery({
    queryKey: ["workorders", "summary"],
    queryFn: async () => {
      const { data } = await api.get<Paginated<WorkOrder>>("/workorders/", { params: { page_size: 10 } });
      return data;
    },
  });

  return (
    <div className="flex flex-col gap-6">
      <header>
        <h1 className="text-2xl font-semibold">Welcome{user?.email ? `, ${user.email}` : ""}</h1>
        <p className="text-muted-foreground">Role: {user?.role}</p>
      </header>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Open work orders</CardTitle>
            <CardDescription>Total, all statuses.</CardDescription>
          </CardHeader>
          <CardContent className="text-3xl font-bold">{workorders?.count ?? "—"}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Role</CardTitle>
            <CardDescription>Your current access level.</CardDescription>
          </CardHeader>
          <CardContent className="text-xl">{user?.role}</CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>API</CardTitle>
            <CardDescription>Backend base URL.</CardDescription>
          </CardHeader>
          <CardContent className="text-sm break-all">
            {import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1"}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
