import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";

interface WorkOrder {
  id: string;
  number: string;
  status: string;
  priority: string;
  scheduled_start: string | null;
  customer_name: string;
  location_label: string;
}

interface Paginated<T> { count: number; results: T[] }

const statusVariant: Record<string, "default" | "secondary" | "warning" | "success" | "destructive"> = {
  DRAFT: "secondary",
  SCHEDULED: "default",
  EN_ROUTE: "default",
  IN_PROGRESS: "warning",
  ON_HOLD: "secondary",
  COMPLETED: "success",
  CANCELLED: "destructive",
};

export function WorkOrdersPage() {
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["workorders", { search }],
    queryFn: async () => {
      const { data } = await api.get<Paginated<WorkOrder>>("/workorders/", {
        params: search ? { search } : {},
      });
      return data;
    },
  });

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-2xl font-semibold">Work orders</h1>
        <Input
          placeholder="Search number, description, customer…"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="max-w-sm"
        />
      </div>
      <Card>
        <CardHeader>
          <CardTitle>{data?.count ?? 0} work orders</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <table className="w-full text-sm">
            <thead className="border-b border-border bg-muted/50 text-left">
              <tr>
                <th className="px-4 py-2">Number</th>
                <th className="px-4 py-2">Customer</th>
                <th className="px-4 py-2">Location</th>
                <th className="px-4 py-2">Priority</th>
                <th className="px-4 py-2">Status</th>
                <th className="px-4 py-2">Scheduled</th>
              </tr>
            </thead>
            <tbody>
              {isLoading && (
                <tr>
                  <td colSpan={6} className="px-4 py-6 text-center text-muted-foreground">
                    Loading…
                  </td>
                </tr>
              )}
              {!isLoading && (data?.results?.length ?? 0) === 0 && (
                <tr>
                  <td colSpan={6} className="px-4 py-6 text-center text-muted-foreground">
                    No work orders yet.
                  </td>
                </tr>
              )}
              {data?.results?.map((wo) => (
                <tr key={wo.id} className="border-b border-border last:border-0 hover:bg-muted/30">
                  <td className="px-4 py-2 font-medium">
                    <Link to={`/workorders/${wo.id}`} className="text-primary hover:underline">
                      {wo.number}
                    </Link>
                  </td>
                  <td className="px-4 py-2">{wo.customer_name}</td>
                  <td className="px-4 py-2">{wo.location_label}</td>
                  <td className="px-4 py-2">
                    <Badge variant="outline">{wo.priority}</Badge>
                  </td>
                  <td className="px-4 py-2">
                    <Badge variant={statusVariant[wo.status] ?? "default"}>{wo.status}</Badge>
                  </td>
                  <td className="px-4 py-2 text-muted-foreground">
                    {wo.scheduled_start ? new Date(wo.scheduled_start).toLocaleString() : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
