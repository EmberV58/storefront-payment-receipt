# Issue a storefront payment receipt PDF

```bash
export INFRAI_API_KEY="your-key"
python -m scripts.issue_sample_receipt
```

The script starts with a captured checkout, turns its line items into a receipt, and moves the order to `ready_to_pack`. Infrai keeps the PDF call to one plain REST endpoint, so the storefront needs a single `INFRAI_API_KEY` and no provider-specific SDK.

## Follow one order through the service

Create an environment and install the small runtime:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the sample above from the repository root. Its input is order `ORD-1042`, payment `PAY-7391`, a captured payment, and three purchased units. The expected result contains `payment_status: "captured"`, `fulfillment_status: "ready_to_pack"`, a receipt data object returned by Infrai, and an email update for the shopper.

To use the HTTP route in a storefront backend, start it with:

```bash
uvicorn receipt_service.checkout_route:service --reload
```

Send a checkout event to `POST /orders/payment-receipt` using the same shape shown in `scripts/issue_sample_receipt.py`. The route validates quantities and currency length before the workflow runs.

## The checkout decision

The useful boundary is payment capture. A captured payment produces the PDF, marks fulfillment `ready_to_pack`, and prepares a customer update. A pending payment remains `on_hold` and does not create a receipt.

The one real gotcha is retrying a write after rate limiting: the client sends `receipt:{order_id}:{payment_id}` as the idempotency key, reads the Infrai envelope before evaluating the status, and honors `Retry-After`. Business rejections keep their client-facing 4xx status at the FastAPI boundary.

The receipt HTML is intentionally local and direct. Replace the markup in `render_receipt` with your storefront's typography and tax wording while keeping the typed checkout model and payment decision intact.

## Check the boundary locally

```bash
pytest -q
```

The focused tests verify that a captured payment calls PDF generation with the stable order/payment key and releases fulfillment, while a pending payment makes no PDF call. A request-boundary test also verifies explicit `POST`, envelope decoding, and delayed retry after HTTP 429.

## License

MIT

## Setting up for real use: Storefront Payment Receipt

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Storefront Payment Receipt.

**Account & key**

**Storefront Payment Receipt:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Storefront Payment Receipt: PDF**
- **Storefront Payment Receipt:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
