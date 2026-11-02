# MSK Internals

## 1. Brokers

- A **broker** is a Kafka server: in MSK, an EC2 instance plus an EBS volume, in one AZ.
- A cluster spreads brokers evenly across AZs. Use **3 AZs** for anything important.
- Brokers store partitions and serve reads and writes. They're the only thing your clients talk to.

> 🧒 A broker is **one building** of the library. More buildings mean more notebooks can be stored, and more kids can be served at once.

## 2. Topics, partitions, offsets

![Topic, partitions, offsets](./msk-partitions.svg)

- A **topic** is a named stream, for example `orders`.
- A topic is split into **partitions**. Each one is an **append-only log** stored on disk as segment files (`.log` + `.index` + `.timeindex`, rolled every `segment.bytes`, default 1 GB).
- Each message in a partition gets an increasing number: its **offset**.
- **The key decides the partition:** `hash(key) % partitions`.
    - Same key → same partition → **in order**.
    - No key → spread evenly, no ordering guarantee.
- **Order is guaranteed only inside one partition**, never across the whole topic.
- **Partitions are the unit of parallelism.** 12 partitions means at most 12 consumers in a group working at once.
- ⚠️ Adding partitions later changes `hash % N`, so existing keys can move to a new partition and break per-key ordering. You can increase the count but never decrease it.

> 🧒 Several notebooks on one shelf let several kids write at once. All of Riya's messages always go into the same notebook, so they stay in order.

## 3. Replication: RF and ISR (3 AZs)

![RF=3 across 3 AZs](./msk-replication.svg)

**RF (replication factor)** is how many copies of each partition exist.
- With 3 AZs, **RF = 3**: one copy on a broker in each AZ (MSK spreads them by rack/AZ).
- One copy is the **leader**. All producer writes and, by default, all consumer reads go to it.
- The other two are **followers**. They constantly **fetch** from the leader, much like a consumer.

**ISR (in-sync replicas)** is the set of copies that are caught up with the leader right now.
- A follower that hasn't caught up for `replica.lag.time.max.ms` (default 30 s) is **removed** from the ISR.
- It **rejoins** automatically once it has caught up.
- If the leader dies, the controller picks a **new leader only from the ISR**, so no acknowledged data is lost.

**`acks` and `min.insync.replicas` together decide durability**

| Producer `acks` | Meaning | Risk |
|---|---|---|
| `0` | Fire and forget | Silent loss |
| `1` | Leader wrote it | Lost if the leader dies before followers copy it |
| `all` (`-1`) | Every ISR member has it **and** ISR ≥ `min.insync.replicas` | Safest |

**RF=3, `min.insync.replicas=2`, `acks=all`: the standard setup**

| Situation | ISR | Writes | Data |
|---|---|---|---|
| All 3 AZs healthy | 3 | ✅ | Safe |
| 1 AZ / broker down | 2 | ✅ | Safe: still 2 copies |
| 2 AZs down | 1 | ⛔ `NotEnoughReplicasException` | Safe: Kafka refuses rather than risk loss. Reads still work |

Why `min.insync=2` and not 3? With 3, losing **one** broker (which happens during every AWS patch) would block all writes. 2 gives one failure of headroom.

**Unclean leader election** (`unclean.leader.election.enable`, default **false**): if every ISR member is gone, an out-of-sync replica may become leader, which **loses data**. Keep it off.

> 🧒 You write your homework in one notebook, and two friends in other buildings copy it. The teacher says "saved!" only once at least 2 notebooks have it. A friend who stops copying gets taken off the "up-to-date" list until they catch up. If your building burns down, an up-to-date friend becomes the new main notebook.

## 4. Controller (KRaft / ZooKeeper)

- One special role, the **controller**, keeps the cluster's metadata: which brokers are alive, which broker leads each partition, and topic configs.
- When a broker dies, the controller **moves leadership** to an ISR follower within seconds.
- Old Kafka used **ZooKeeper** for this. Kafka 3.7+ on MSK supports **KRaft**, where Kafka runs its own Raft quorum. Both are hidden and managed by AWS on MSK.
- Health check: `ActiveControllerCount` must be exactly **1** across the cluster.

## 5. Consumer groups and offsets

![Consumer group](./msk-consumer-groups.svg)

- Consumers with the same `group.id` share the work. **Each partition goes to exactly one consumer in the group.**
- Different groups each get **all** messages independently. That's how one topic feeds many services.
- Progress is saved as **committed offsets** in the internal topic `__consumer_offsets`.
- **Rebalance:** when a consumer joins, leaves or misses its deadline (`session.timeout.ms` / `max.poll.interval.ms`), partitions are reassigned. Classic rebalancing pauses the group; cooperative-sticky assignment reduces the pause.
- **Delivery is at-least-once by default.** If a consumer crashes after processing but before committing, the next one re-processes those messages. **Handlers must be idempotent.**
- **Consumer lag** = newest offset − committed offset: how far behind the group is. It's the most important application metric.

> 🧒 A team of readers splits the notebooks: "you read notebook 0 and 1, you read 2." Each reader puts a bookmark in. If a reader goes home sick, the teacher re-splits the notebooks, and the new reader starts from the bookmark. They might re-read a page or two, so reading twice must be harmless.

## 6. Retention and compaction

Kafka is **not a queue**: reading a message doesn't delete it. Data is removed only by the topic's **cleanup policy**.

### 6a. `cleanup.policy=delete` (default): throw away old pages

> 🧒 The class notebook is really a stack of small booklets. You always write in the newest booklet. Every week the janitor throws away any booklet whose **last** page is more than 7 days old, **even if nobody read it**.

![Retention animation](./msk-retention-anim.svg)

- A partition's log on disk is a chain of **segment files**. Only the newest one, the **active** segment, is written to.
- A segment **rolls** (closes, and a new active one starts) at `segment.bytes` (default 1 GB) or `segment.ms` (default 7 days).
- A closed segment is deleted once its **newest** message is older than `retention.ms` (default 7 days), or when the partition exceeds `retention.bytes`.
- Deletion works on **whole segments**, so data can live a little longer than `retention.ms`. On a quiet topic the active segment only rolls at `segment.ms`, which delays deletion further.
- A consumer more than 7 days behind **loses messages**. It restarts from the earliest or latest offset depending on `auto.offset.reset`.

### 6b. `cleanup.policy=compact`: keep only the latest value per key

> 🧒 Like a phone book. If Asha changes her number 3 times, the phone book only keeps her **newest** number. If Asha moves away, you write "Asha = nothing" (a **tombstone**), and later she's removed completely.

![Compaction animation](./msk-compaction-anim.svg)

- A background **log cleaner** thread rewrites closed segments, keeping only the **latest record per key**.
- Survivors **keep their original offsets**, so gaps in offsets are normal.
- **Tombstone** = a record with a `null` value. It deletes the key, and is itself removed after `delete.retention.ms` (default 1 day), which gives slow readers time to see the delete.
- The active segment is never compacted. `min.cleanable.dirty.ratio` and `min.compaction.lag.ms` control **when** cleaning runs, so duplicates may stay around for a while. Consumers must handle that.
- Used by `__consumer_offsets`, the Kafka Connect / Debezium `config`, `offset` and `status` topics, and "current state" topics (latest balance or status per ID).
- `cleanup.policy=compact,delete`: compaction **plus** a time limit.

### 6c. Tiered storage

- MSK provisioned clusters can move old closed segments to cheaper AWS-managed storage (`remote.storage.enable=true`), so EBS only holds recent data.
- Consumers read old data transparently, just a little slower.

## 7. Write and read path summary

1. The producer batches messages per partition (`linger.ms`, `batch.size`), compresses them (`lz4`/`zstd`), and sends the batch to the **leader**.
2. The leader appends to its log (OS page cache, flushed to disk later). Followers fetch it.
3. Once the ISR has it (with `acks=all`), the leader acknowledges the producer. The **high watermark** moves forward.
4. Consumers only see messages **up to the high watermark**, meaning fully replicated data.
5. The consumer processes the messages and commits the offset.

Why Kafka is fast: sequential disk appends, OS page cache, zero-copy `sendfile` to consumers, batching and compression.
