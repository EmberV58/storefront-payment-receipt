import httpx

from receipt_service.infrai_pdf import InfraiPdfClient


def test_generate_decodes_envelope_and_retries_rate_limit() -> None:
    requests: list[httpx.Request] = []
    sleeps: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if len(requests) == 1:
            return httpx.Response(
                429,
                headers={"Retry-After": "2"},
                json={
                    "ok": False,
                    "data": None,
                    "error": {"message": "Retry the request"},
                    "metadata": {},
                },
            )
        return httpx.Response(
            200,
            json={"ok": True, "data": {"document_id": "pdf_1042"}, "error": None, "metadata": {}},
        )

    client = InfraiPdfClient(
        api_key="test-key",
        transport=httpx.MockTransport(handler),
        sleep=sleeps.append,
    )
    try:
        result = client.generate_receipt("<h1>Receipt</h1>", "receipt:ORD-1042:PAY-7391")
    finally:
        client.close()

    assert result == {"document_id": "pdf_1042"}
    assert sleeps == [2.0]
    assert len(requests) == 2
    assert requests[1].method == "POST"
    assert requests[1].headers["Idempotency-Key"] == "receipt:ORD-1042:PAY-7391"
