import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useParams } from "react-router-dom";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { useAppSelector } from "@/store/hooks";

interface Task { id: string; title: string; order: number; completed: boolean }
interface Assignment { id: string; technician_name: string; role: string }
interface PartUsage { id: string; part_sku: string; part_name: string; quantity: number; unit_price: string }

interface WorkOrder {
  id: string;
  number: string;
  status: string;
  priority: string;
  description: string;
  customer_name: string;
  location_label: string;
  scheduled_start: string | null;
  tasks: Task[];
  assignments: Assignment[];
  part_usages: PartUsage[];
}

export function WorkOrderDetailPage() {
  const { id } = useParams<{ id: string }>();
  const user = useAppSelector((s) => s.auth.user);
  const qc = useQueryClient();

  const { data: wo, isLoading } = useQuery({
    queryKey: ["workorder", id],
    queryFn: async () => {
      const { data } = await api.get<WorkOrder>(`/workorders/${id}/`);
      return data;
    },
    enabled: !!id,
  });

  const transition = useMutation({
    mutationFn: async (action: "start" | "complete" | "cancel") => {
      const { data } = await api.post<WorkOrder>(`/workorders/${id}/${action}/`, {});
      return data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["workorder", id] });
      qc.invalidateQueries({ queryKey: ["workorders"] });
    },
  });

  const completeTask = useMutation({
    mutationFn: async (taskId: string) => {
      const { data } = await api.post<WorkOrder>(`/workorders/${id}/tasks/${taskId}/complete/`, {});
      return data;
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: ["workorder", id] }),
  });

  if (isLoading || !wo) return <p>Loading…</p>;

  const canTransition =
    user && ["ADMIN", "DISPATCHER", "TECHNICIAN"].includes(user.role);

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold">{wo.number}</h1>
          <p className="text-muted-foreground">
            {wo.customer_name} — {wo.location_label}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="outline">{wo.priority}</Badge>
          <Badge>{wo.status}</Badge>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Description</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="whitespace-pre-wrap text-sm">{wo.description || "—"}</p>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Tasks</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-2">
            {wo.tasks.length === 0 && <p className="text-sm text-muted-foreground">No tasks.</p>}
            {wo.tasks.map((t) => (
              <div key={t.id} className="flex items-center justify-between rounded-md border border-border p-2 text-sm">
                <span className={t.completed ? "line-through text-muted-foreground" : ""}>
                  {t.order}. {t.title}
                </span>
                {!t.completed && canTransition && (
                  <Button size="sm" variant="ghost" onClick={() => completeTask.mutate(t.id)}>
                    Mark done
                  </Button>
                )}
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Assignments</CardTitle>
          </CardHeader>
          <CardContent className="flex flex-col gap-2 text-sm">
            {wo.assignments.length === 0 && <p className="text-muted-foreground">Unassigned.</p>}
            {wo.assignments.map((a) => (
              <div key={a.id} className="flex items-center justify-between rounded-md border border-border p-2">
                <span>{a.technician_name}</span>
                <Badge variant="outline">{a.role}</Badge>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Parts used</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <table className="w-full text-sm">
            <thead className="border-b border-border bg-muted/50 text-left">
              <tr>
                <th className="px-4 py-2">SKU</th>
                <th className="px-4 py-2">Name</th>
                <th className="px-4 py-2">Qty</th>
                <th className="px-4 py-2">Unit price</th>
              </tr>
            </thead>
            <tbody>
              {wo.part_usages.length === 0 && (
                <tr>
                  <td colSpan={4} className="px-4 py-4 text-center text-muted-foreground">
                    No parts logged.
                  </td>
                </tr>
              )}
              {wo.part_usages.map((p) => (
                <tr key={p.id} className="border-b border-border last:border-0">
                  <td className="px-4 py-2 font-mono">{p.part_sku}</td>
                  <td className="px-4 py-2">{p.part_name}</td>
                  <td className="px-4 py-2">{p.quantity}</td>
                  <td className="px-4 py-2">{p.unit_price}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>

      {canTransition && (
        <div className="flex gap-2">
          <Button onClick={() => transition.mutate("start")} disabled={wo.status === "IN_PROGRESS"}>
            Start
          </Button>
          <Button variant="secondary" onClick={() => transition.mutate("complete")} disabled={wo.status === "COMPLETED"}>
            Complete
          </Button>
          <Button variant="destructive" onClick={() => transition.mutate("cancel")} disabled={wo.status === "CANCELLED"}>
            Cancel
          </Button>
        </div>
      )}
    </div>
  );
}
