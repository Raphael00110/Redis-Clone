# Mini-Redis (Python)

A multi-threaded, in-memory Redis clone built from scratch in Python using raw TCP sockets—zero external libraries required.

---

## Key Features

* **Multi-Threaded TCP Server:** Handles concurrent client connections on `127.0.0.1:6370` using daemon worker threads and a bounded `64 KB` (`65,536` bytes) newline buffer to prevent partial-read and sticky-packet issues.
* **Thread-Safe Storage Engine:** Protects all reads, writes, and background workers with `threading.RLock` inside an encapsulated `Store` class.
* **Dual Key Expiration:** Combines on-access **lazy expiration** with a background **active expiration** janitor thread (`1.5s` interval) to prevent memory leaks.
* **Append-Only File (AOF) Persistence:** Logs mutating commands to `append.aof` with `flush()` + `os.fsync()` durability and replays state on startup using absolute `EXPIREAT` Unix timestamps.
* **Strings, Counters & Lists:** Supports key-value storage, atomic integer increments, TTL inspection, and double-ended list queues with type safety.

---

## Supported Commands

| Category | Commands |
| :--- | :--- |
| **Strings & Keys** | `PING`, `SET`, `GET`, `DEL`, `EXISTS`, `INCR` |
| **Key Expiration** | `EXPIRE`, `EXPIREAT`, `TTL` |
| **List Operations** | `LPUSH`, `RPUSH`, `LPOP`, `RPOP`, `LRANGE` |

---

## Quick Start

1. **Start the server:**
   ```bash
   python network.py
   ```

2. **Connect the interactive CLI client (in a second terminal):**
   ```bash
   python test.py
   ```

### Example Session
```text
mini-redis> SET user:101 Alice
OK
mini-redis> EXPIRE user:101 30
OK
mini-redis> TTL user:101
28
mini-redis> INCR views
1
mini-redis> RPUSH tasks "build resp parser"
1
mini-redis> LRANGE tasks 0 -1
['build resp parser']
```

---

## Architecture & Project Files

```text
├── network.py   # TCP socket server loop, startup AOF replay, and background expiration daemon
├── handler.py   # Bounded socket reader, command parser/executor, and AOF replay loader
├── storage.py   # Thread-safe Store class, lazy/active expiration, and fsync AOF writer
└── test.py      # Interactive TCP CLI client
```

---

## Roadmap
* [x] Multi-threaded TCP server & bounded `64 KB` stream framing
* [x] Atomic `INCR`, `TTL`, and dual lazy/active expiration
* [x] List data structure (`LPUSH`, `RPUSH`, `LPOP`, `RPOP`, `LRANGE`)
* [x] Durable Append-Only File (`append.aof`) persistence with `EXPIREAT` replay
* [ ] RESP (Redis Serialization Protocol) support for `redis-cli` and `redis-py`
