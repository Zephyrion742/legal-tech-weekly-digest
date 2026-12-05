"""Weekly legal-tech digest: intake, signed delivery, and deadline follow-up."""
from dataclasses import dataclass, asdict
import os
import infrai


@dataclass(frozen=True)
class Matter:
    matter_id: str
    client: str
    signed_document: str
    deadline: str


def build_digest(matters: list[Matter]) -> dict:
    """Produce the business payload a weekly digest worker will send."""
    return {"matters": [asdict(matter) for matter in matters], "count": len(matters)}


def schedule_digest() -> str:
    job = infrai.cron.create(
        cron_expr="0 9 * * 1",
        task=os.environ["LEGAL_DIGEST_WEBHOOK_URL"],
    )
    return job["job_id"]


def publish_digest(matters: list[Matter]) -> dict:
    return infrai.queue.publish(queue=os.environ["LEGAL_DIGEST_QUEUE"], payload=build_digest(matters))


def consume_one() -> dict | None:
    queue = os.environ["LEGAL_DIGEST_QUEUE"]
    result = infrai.queue.consume(queue=queue, max_messages=1, visibility_timeout=60)
    messages = result.get("items") or []
    if not messages:
        return None
    message = messages[0]
    infrai.queue.ack(queue=queue, message_id=message["message_id"])
    return message


if __name__ == "__main__":
    sample = [Matter("M-104", "Acme Health", "settlement.pdf", "2026-10-02")]
    os.environ["LEGAL_DIGEST_QUEUE"]
    job_id = schedule_digest()
    try:
        print("scheduled job:", job_id)
        print("published:", publish_digest(sample))
    finally:
        infrai.cron.delete(job_id)
