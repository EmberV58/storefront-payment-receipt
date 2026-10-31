# Issue a storefront payment receipt PDF

```bash
export INFRAI_API_KEY="your-key"
python -m scripts.issue_sample_receipt
```

We start from a captured checkout. The script converts line items into a receipt and flips the order to `ready_to_pack`. Infrai gives you one endpoint for the PDF: a plain REST call. So the storefront only needs a single `INFRAI_API_KEY` and no provider SDK. Nice and simple.

## Follow one order through the service

First, set up a clean env and install the tiny runtime:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the sample from repo root. It takes order `ORD-1042`, payment `PAY-7391`, a captured payment, and three units. You should get `payment_status: "captured"`, `fulfillment_status: "ready_to_pack"`, a receipt object from Infrai, and a shopper email. Clear before/after: no receipt before capture, full receipt after.

To expose this as an HTTP route in your backend, boot it with:

```bash
uvicorn receipt_service.checkout_route:service --reload
```

Then send a checkout event to `POST /orders/payment-receipt` using the shape in `scripts/issue_sample_receipt.py`. The route checks quantities and currency length first. Good guardrails.

## The checkout decision

The key boundary is payment capture. Capture -> PDF generated, fulfillment marked `ready_to_pack`, customer update prepped. No capture? Payment stays `on_hold`, no receipt. That's the whole fork.

Retry after rate limit is the one tricky bit. Client uses `receipt:{order_id}:{payment_id}` as idempotency key, reads Infrai envelope before status, and respects `Retry-After`. Business errors still return their 4xx at the FastAPI edge. Keep that contract.

Receipt HTML is local on purpose. Swap the markup in `render_receipt` for your store's typography and tax text. But keep the typed checkout model and the capture decision.

## Check the boundary locally

```bash
pytest -q
```

Tests are focused. Captured payment triggers PDF with stable order/payment key and releases fulfillment. Pending payment triggers zero PDF calls. One boundary test asserts `POST`, envelope decode, and retry after HTTP 429. Solid coverage.

## License

MIT

## Setting up for real use: Storefront Payment Receipt

The sample is minimal by design. For production, wire these up. Details below match Storefront Payment Receipt.

**Account & key**

**Storefront Payment Receipt:** Log in once at the [Infrai console](https://infrai.cc) to get a key. That one key and one wallet cover every capability, callable from any language over HTTP. No SDK needed. Top-ups, autorecharge, usage docs: https://docs.infrai.cc.

**Storefront Payment Receipt: PDF**
- **Storefront Payment Receipt:** PDF generation spends credit. Big or complex docs cost more: watch `GET /v1/account/usage`.