import { useQuery } from "@tanstack/react-query";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";

interface Customer { id: string; name: string; type: string; billing_email: string; locations: { id: string; label: string; city: string }[] }
interface Paginated<T> { count: number; results: T[] }

export function CustomersPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["customers"],
    queryFn: async () => {
      const { data } = await api.get<Paginated<Customer>>("/customers/");
      return data;
    },
  });

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold">Customers</h1>
      <Card>
        <CardHeader>
          <CardTitle>{data?.count ?? 0} customers</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <table className="w-full text-sm">
            <thead className="border-b border-border bg-muted/50 text-left">
              <tr>
                <th className="px-4 py-2">Name</th>
                <th className="px-4 py-2">Type</th>
                <th className="px-4 py-2">Billing email</th>
                <th className="px-4 py-2">Locations</th>
              </tr>
            </thead>
            <tbody>
              {isLoading && (
                <tr>
                  <td colSpan={4} className="px-4 py-4 text-center text-muted-foreground">
                    Loading…
                  </td>
                </tr>
              )}
              {data?.results?.map((c) => (
                <tr key={c.id} className="border-b border-border last:border-0 hover:bg-muted/30">
                  <td className="px-4 py-2 font-medium">{c.name}</td>
                  <td className="px-4 py-2 text-muted-foreground">{c.type}</td>
                  <td className="px-4 py-2 text-muted-foreground">{c.billing_email || "—"}</td>
                  <td className="px-4 py-2 text-muted-foreground">
                    {c.locations.map((l) => `${l.label} (${l.city})`).join(", ") || "—"}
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
