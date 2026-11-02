# MSK: Operating It Well

> 🧒 AWS keeps the library building standing. **You** must make sure the shelves don't overflow, readers keep up, the doors let the right kids in, and somebody notices when a notebook stops being copied.

## 1. Capacity and sizing

- **Size for network and partitions, not just CPU.**
    - Each broker has a network throughput ceiling that depends on its instance type.
    - Replication multiplies traffic: with RF=3, every 1 MB/s written turns into about 2 MB/s of follower traffic.
- **Partition limits per broker:** there's a recommended maximum per instance size (for example about 1000 on `kafka.m5.large`, more on larger sizes).
    - Count *replicas*: partitions × RF ÷ brokers.
    - Creating per-environment copies of topics grows this quickly.
- **Broker count:** use a multiple of the AZ count (3, 6, 9…) so replicas spread evenly.
- **CPU:** keep `CpuUser + CpuSystem` below about **60%**. Maintenance moves load onto the brokers that stay up.

## 2. Storage (the #1 outage cause)

- A **full disk makes the broker go offline**.
- MSK EBS storage can **grow but never shrink**. Enable **storage auto-scaling**, and alert at about 70% of `KafkaDataLogsDiskUsed`.
- Control usage with `retention.ms` / `retention.bytes` on each topic, or tiered storage.
- Express brokers remove most disk management.

## 3. Topic defaults to set (cluster configuration)

| Setting | Recommended | Why |
|---|---|---|
| `default.replication.factor` | 3 | One copy per AZ |
| `min.insync.replicas` | 2 | Survive 1 broker down with `acks=all` |
| `auto.create.topics.enable` | **false** | A typo creates a junk topic with default settings |
| `unclean.leader.election.enable` | false | Never trade data for availability |
| `num.partitions` | Choose deliberately | Can increase later, never decrease |
| `delete.topic.enable` | true | So cleanup actually works |

Changing a cluster configuration on MSK triggers a **rolling restart** of the brokers.

## 4. Producer settings

- `acks=all` and `enable.idempotence=true` (default on in Kafka clients 3.0+). Idempotence prevents duplicates when a send is retried.
- Retries plus `delivery.timeout.ms` so the client rides through leader changes during patching.
- Batching: `linger.ms` 5–20 ms, `compression.type=lz4` or `zstd`. That means less network and less disk.
- **Pick keys carefully:** one very busy key creates one **hot partition** that you can't scale out of.

## 5. Consumer settings

- **Idempotent processing.** Delivery is at-least-once, so duplicates **will** happen.
- Commit offsets **after** processing, not before.
- `max.poll.interval.ms`: if handling one poll's batch takes longer, the consumer is thrown out of the group, which causes a **rebalance storm**. Lower `max.poll.records` or speed up handling.
- Use the `cooperative-sticky` assignor to reduce rebalance pauses.
- Number of consumers ≤ number of partitions. Extra consumers sit idle.
- Have a plan for messages that keep failing: a **dead-letter topic** with retries, so one bad message doesn't block the partition.

## 6. Networking and auth

![Clients must reach every broker](./msk-networking.svg)

- The client calls the **bootstrap** address, gets the full broker list, and then connects **directly to each broker**. Security groups, NACLs, peering and Transit Gateway routes must allow **every** broker.
- If only some brokers are reachable, you get intermittent timeouts that look random.

| Auth | Port | Notes |
|---|---|---|
| Plaintext | 9092 | Avoid |
| TLS | 9094 | Encryption in transit; mTLS uses ACM Private CA |
| SASL/SCRAM | 9096 | Username/password kept in Secrets Manager (KMS-encrypted) |
| IAM | 9098 | Kafka actions in IAM policies; needs the `aws-msk-iam-auth` library |

- Encryption at rest with KMS is always on.
- With IAM auth, permissions are Kafka actions on cluster, topic and group ARNs, such as `kafka-cluster:WriteData` and `ReadData`. **Group permissions are needed too.**
- Public access and multi-VPC connectivity are opt-in features with their own ports and bootstrap addresses.

## 7. Maintenance and upgrades

- AWS patches **one broker at a time**. Leaders move, and clients see `NotLeaderForPartition` or brief timeouts, which they must retry through.
- Kafka **version upgrades are one-way**. Test clients on stage first.
- Changing the instance type or storage is also a rolling operation. Do it outside busy hours.
- Check `UnderReplicatedPartitions` is 0 **before** any change. Never start maintenance on a cluster that's already degraded.

## 8. Monitoring: alerts that matter

| Metric | Alert when | Meaning |
|---|---|---|
| `OfflinePartitionsCount` | > 0 | Partition has no leader: **outage** |
| `UnderReplicatedPartitions` | > 0 for 5+ min | Copies are behind; durability at risk |
| `ActiveControllerCount` | ≠ 1 (cluster sum) | Controller problem |
| `KafkaDataLogsDiskUsed` | > 70% | Disk filling up |
| `CpuUser + CpuSystem` | > 60% | Not enough headroom for maintenance |
| `MaxOffsetLag` / `EstimatedMaxTimeLag` | Above your SLO | Consumers are falling behind |
| Client errors / throttling | Any sustained | Quotas or auth problems |

- Set the monitoring level to at least `PER_TOPIC_PER_BROKER` (consumer lag needs per-group metrics).
- Or turn on **open monitoring**: Prometheus JMX and node exporters on each broker.

## 9. Cost

- You pay for broker hours, storage (GB-month, never shrinks) and data transfer.
- **Replication between brokers in different AZs is free** inside MSK. **Client ↔ broker traffic across AZs is billed.**
    - Set `client.rack` = the consumer's AZ ID, plus `replica.selector.class=RackAwareReplicaSelector` on the cluster, so consumers read from the replica **in their own AZ**.
- Unused topics and partitions still cost disk and push you toward the partition limit, so clean them up.

## 10. Kafka Connect / Debezium specifics

- Connect keeps its state in 3 internal topics: `config`, `offset` and `status`.
    - They must have **RF=3** and `cleanup.policy=compact`.
    - `config` must have **1 partition**.
- If the offset topic is lost or reset, the connector replays the **whole** source or skips data.
- On MSK with `auto.create.topics.enable=false`, create those topics yourself, or let Connect create them with explicit `*.replication.factor` settings.

## 11. Quick checklist

- [ ] 3 AZs, broker count a multiple of 3
- [ ] RF=3, `min.insync.replicas=2`, auto-create off
- [ ] Storage auto-scaling + disk alert
- [ ] Producers: `acks=all`, idempotence, retries
- [ ] Consumers: idempotent, commit after processing, dead-letter topic, lag alert
- [ ] Every broker reachable on the right auth port
- [ ] Alerts: offline partitions, under-replicated partitions, controller, disk, CPU, lag
- [ ] `client.rack` for AZ-local reads
- [ ] Retention set per topic; unused topics cleaned up
