declare const brand: unique symbol;

export type OrderId = string & { readonly [brand]: "OrderId" };
export type CustomerId = string & { readonly [brand]: "CustomerId" };

export function orderId(value: string): OrderId {
  if (value.trim() === "") throw new RangeError("blank order id");
  return value as OrderId;
}

export function customerId(value: string): CustomerId {
  if (value.trim() === "") throw new RangeError("blank customer id");
  return value as CustomerId;
}
