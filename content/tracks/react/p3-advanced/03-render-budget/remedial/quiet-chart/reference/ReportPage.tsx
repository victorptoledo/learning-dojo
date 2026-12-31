import { useState, type ReactNode } from "react";
import { count } from "./measure.ts";

export type Sale = { id: number; year: number; amount: number };

function sum(sales: readonly Sale[]): number {
  count("total");
  return sales.reduce((total, sale) => total + sale.amount, 0);
}

function SalesChart({ sales }: { sales: readonly Sale[] }): ReactNode {
  count("chart");
  return (
    <figure aria-label="Sales">
      {sales.map((sale) => (
        <div key={sale.id} style={{ width: sale.amount }}>
          {sale.amount}
        </div>
      ))}
      <figcaption>Total: {sum(sales)}</figcaption>
    </figure>
  );
}

function Title(): ReactNode {
  const [title, setTitle] = useState("");
  return (
    <>
      <label>
        Title
        <input value={title} onChange={(event) => setTitle(event.target.value)} />
      </label>
      <h1>{title || "Untitled report"}</h1>
    </>
  );
}

export function ReportPage({ sales }: { sales: readonly Sale[] }): ReactNode {
  const [only2026, setOnly2026] = useState(false);
  const shown = sales.filter((sale) => !only2026 || sale.year === 2026);

  return (
    <main>
      <Title />
      <label>
        <input type="checkbox" checked={only2026} onChange={(event) => setOnly2026(event.target.checked)} />
        Only 2026
      </label>
      <SalesChart sales={shown} />
    </main>
  );
}
