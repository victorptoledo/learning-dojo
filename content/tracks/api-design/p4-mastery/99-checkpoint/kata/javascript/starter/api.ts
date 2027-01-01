import { InvoiceStore, PaymentGateway, Tenants } from "./billing.ts";
import { Router } from "./http.ts";
import { addInvoiceRoutes } from "./invoiceApi.ts";
import { addPaymentRoutes } from "./paymentApi.ts";
import { toProblem } from "./problems.ts";

/** The billing API. Written for you. */
export function createApi(tenants: Tenants, store: InvoiceStore, gateway: PaymentGateway): Router {
  const router = new Router().onError(toProblem);
  addInvoiceRoutes(router, tenants, store);
  addPaymentRoutes(router, tenants, store, gateway);
  return router;
}
