import { useQuery } from "@tanstack/react-query";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";

interface Part { id: string; sku: string; name: string; unit_price: string; on_hand_qty: number; category_name?: string }
interface Paginated<T> { count: number; results: T[] }

export function PartsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["parts"],
    queryFn: async () => {
      const { data } = await api.get<Paginated<Part>>("/parts/");
      return data;
    },
  });

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-semibold">Parts</h1>
      <Card>
        <CardHeader>
          <CardTitle>{data?.count ?? 0} parts</CardTitle>
        </CardHeader>
        <CardContent className="p-0">
          <table className="w-full text-sm">
            <thead className="border-b border-border bg-muted/50 text-left">
              <tr>
                <th className="px-4 py-2">SKU</th>
                <th className="px-4 py-2">Name</th>
                <th className="px-4 py-2">Category</th>
                <th className="px-4 py-2">Unit price</th>
                <th className="px-4 py-2">On hand</th>
              </tr>
            </thead>
            <tbody>
              {isLoading && (
                <tr>
                  <td colSpan={5} className="px-4 py-4 text-center text-muted-foreground">
                    Loading…
                  </td>
                </tr>
              )}
              {data?.results?.map((p) => (
                <tr key={p.id} className="border-b border-border last:border-0 hover:bg-muted/30">
                  <td className="px-4 py-2 font-mono">{p.sku}</td>
                  <td className="px-4 py-2">{p.name}</td>
                  <td className="px-4 py-2 text-muted-foreground">{p.category_name ?? "—"}</td>
                  <td className="px-4 py-2">${p.unit_price}</td>
                  <td className="px-4 py-2">{p.on_hand_qty}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
