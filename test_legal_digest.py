from legal_digest import Matter, build_digest


def test_digest_keeps_signed_delivery_and_deadline_together():
    matter = Matter("M-1", "Northwind", "signed-order.pdf", "2026-09-30")
    digest = build_digest([matter])
    assert digest == {
        "count": 1,
        "matters": [{
            "matter_id": "M-1",
            "client": "Northwind",
            "signed_document": "signed-order.pdf",
            "deadline": "2026-09-30",
        }],
    }
