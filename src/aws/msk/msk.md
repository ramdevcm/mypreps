# Amazon MSK: Managed Kafka

## 1. Explain it like I'm 10 🧒

Imagine a **library full of notebooks**.

- Some kids **write** messages ("Riya ordered a pizza!"). They are the **producers**.
- Other kids **read** those messages to do their jobs (one bakes the pizza, one sends the bill). They are the **consumers**.
- Notebooks sit on **shelves with names**, like "orders" or "payments". A shelf is a **topic**.
- A shelf has **several notebooks**, so many kids can write at the same time. Each notebook is a **partition**.
- You may only write on the **next empty page**. You can't erase or change old pages. The page number is the **offset**.
- Each reader keeps a **bookmark** so they know where they stopped. That's the **committed offset**.
- The library keeps **photocopies** of every notebook in **3 different buildings**. If one building burns down, nothing is lost. Those are **replicas in 3 AZs**.
- Old pages are thrown away after some days, **even if nobody read them**. That's **retention**.

**Kafka** is the library. **MSK** means AWS owns the building, fixes the lights and replaces broken shelves. **You** still decide how many notebooks, how many copies, and who may enter.

![Kafka as a library of notebooks](./msk-kid-analogy.svg)

## 2. What MSK actually is

Amazon MSK (Managed Streaming for Apache Kafka) runs real, open-source Apache Kafka inside **your VPC**. It isn't a Kafka look-alike: normal Kafka clients, Kafka Connect and Debezium all work as-is.

![MSK overview](./msk-overview.svg)

| AWS manages | You manage |
|---|---|
| Broker EC2 instances, OS, Kafka install | Topics, partitions, replication factor, retention |
| Replacing failed brokers | Capacity: broker size, count, disk |
| Controller quorum (KRaft / ZooKeeper) | Client settings (acks, idempotence, consumer timeouts) |
| Rolling patches | Auth (IAM / SCRAM / mTLS), security groups |
| Attaching EBS storage | Monitoring, alerts, lag, cost |

> Mental model: **MSK removes the server work, not the Kafka work.** Most MSK incidents are Kafka-design or client problems, not AWS problems.

## 3. MSK flavours

| Flavour | What it is | Pick it when |
|---|---|---|
| **Provisioned (Standard brokers)** | You choose instance type, count, EBS size | Default; full control of configs |
| **Provisioned (Express brokers)** | Newer broker type: storage managed for you, faster scaling and recovery | High throughput, don't want to manage disks |
| **Serverless** | No sizing, pay per throughput | Small/spiky workloads; **IAM auth only**, partition and throughput limits |
| **MSK Connect** | Managed Kafka Connect workers | Running connectors (Debezium, S3 sink) without your own workers |

## 4. Where to go next

- [MSK Internals](./msk-internals.md): partitions, replication, RF and ISR, consumer groups
- [MSK: Operating It Well](./msk-operations.md): the checklist of what you must take care of
