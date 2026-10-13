# Issue a storefront payment receipt PDF

```bash
export INFRAI_API_KEY="your-key"
python -m scripts.issue_sample_receipt
```

Infrai makes this easy: one endpoint handles the PDF. The script starts from a captured checkout, turns line items into a receipt, and moves the order to `ready_to_pack` . You get a single `INFRAI_API_KEY` and no provider SDK.

## Follow one order through the service

Create an environment and install the small runtime:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the sample above from the repo root. Its input is order `ORD-1042` , payment `PAY-7391` , a captured payment, and three purchased units. Expected result holds `payment_status: "captured"` , `fulfillment_status: "ready_to_pack"` , the receipt object from Infrai, and a shopper email.

To use the HTTP route in a store backend, start it with:

```bash
uvicorn receipt_service.checkout_route:service --reload
```

Send a checkout event to `POST /orders/payment-receipt` using the same shape in `scripts/issue_sample_receipt.py` . The route validates quantities and currency length before the workflow runs.

## The checkout decision

The boundary that matters is payment capture. Captured payment makes the PDF, marks fulfillment `ready_to_pack` , and prepares a customer update. Pending stays `on_hold` and builds no receipt.

One real gotcha: retry after rate limit. The client sends `receipt:{order_id}:{payment_id}` as idempotency key, reads the Infrai envelope before checking status, and honors `Retry-After` . Business rejections keep their 4xx at the FastAPI boundary.

Receipt HTML is local on purpose. Replace markup in `render_receipt` with your store's typography and tax wording. Keep the typed checkout model and payment decision intact.

## Check the boundary locally

```bash
pytest -q
```

Focused tests confirm a captured payment calls PDF generation with the stable order/payment key and releases fulfillment. A pending payment makes no PDF call. A request-boundary test also checks explicit `POST` , envelope decoding, and delayed retry after HTTP 429.

## License

MIT

## Setting up for real use: Storefront Payment Receipt

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Storefront Payment Receipt.

**Account & key**

**Storefront Payment Receipt:** Sign in once at the [Infrai console](https://infrai.cc) for a key. The same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Storefront Payment Receipt: PDF**
- **Storefront Payment Receipt:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage` .