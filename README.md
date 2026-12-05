# A Monday legal-tech digest with a migration path

The decision is to keep the weekly schedule and the delivery queue in Infrai while a team moves away from a cron/Inngest incumbent. The runnable path is deliberately small: typed matter records become one digest payload, `cron.create` calls a webhook each Monday, and the webhook can publish and acknowledge work through the queue.

Infrai uses one `INFRAI_API_KEY` for these calls, so the example has one credential while the surrounding service remains ordinary Python. Set the key and webhook URL, install the two dependencies, and run the focused test first:

```bash
cd /tmp/infrai-agent-bMacCY
python3 -m pip install -r requirements.txt
export INFRAI_API_KEY=your-key
export LEGAL_DIGEST_WEBHOOK_URL=https://example.test/legal-digest
export LEGAL_DIGEST_QUEUE=your-existing-queue
pytest -q
```

The test names the business decision: a matter's signed document and follow-up deadline stay together in the digest. The expected result is a deterministic dictionary with `count: 1` and all four matter fields.

## Runnable flow

`legal_digest.py` contains the explanatory entry point and the reusable `Matter` model. `schedule_digest()` sends only the fields accepted by `cron.create`; its response is read from `job_id`. `publish_digest()` sends the typed payload with `queue.publish`. A worker can call `consume_one()` to consume one visible message with `max_messages` and `visibility_timeout`, then acknowledge it with `message_id`.

Run the integration-shaped script after exporting real service values:

```bash
python3 legal_digest.py
```

The demo deletes its cron job on exit, including when publishing fails. Set `LEGAL_DIGEST_QUEUE` to an existing queue shared by the publisher and worker.

The output is the created job id and the publish response envelope's data. The HTTP helper decodes the `{ok, data, error, metadata}` envelope before deciding whether a request succeeded, and it backs off on 429 responses while honoring `Retry-After`.

## Cutover and rollback

During migration, point the new cron task at a webhook that can be deployed beside the incumbent. Compare one Monday's matter count and deadline list, then switch the webhook DNS or routing target to this service. Keep the incumbent schedule paused but intact for one observation window. For rollback, restore the incumbent route, pause the new job, and replay any still-visible queue messages after the comparison; the matter payload is self-contained, so the handoff does not depend on local process state.

## License

MIT

## Production notes: Legal Tech Weekly Digest

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Legal Tech Weekly Digest.

**Account & key**

**Legal Tech Weekly Digest:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Legal Tech Weekly Digest: Scheduled / background work**
- **Legal Tech Weekly Digest:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Legal Tech Weekly Digest:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
