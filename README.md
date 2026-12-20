
Mini-Redis (Python)

this is a multi-threaded in-memory (ram) Redis clone built from scratch in Python using TCP sockets.

Features

• Multi-Threaded TCP Server: Handles concurrent clients on 127.0.0.1:6370 with bounded 65536 bit buffering.
• Thread-Safe Storage: it uses threading.RLock across all reads, writes, and background tasks.
• Dual Key Expiration: Combines on-access lazy expiration with a background daemon janitor thread (1.5s interval).
• AOF Persistence: Logs commands to append.aof and replays them on startup using EXPIREAT timestamps.
• Strings & Lists: Supports key-value storage, atomic counters, TTL inspection, and list queues with type safety.

Supported Commands

• Strings & Keys: PING, SET, GET, DEL, EXISTS, INCR
• Expiration: EXPIRE, EXPIREAT, TTL
• Lists: LPUSH, RPUSH, LPOP, RPOP, LRANGE

Quick Start

1. Start the server:bash
python network.py
Use code with caution.
2. Connect the CLI client (in a second terminal):bash
python test.py
Use code with caution.

Project Files

• network.py — TCP server loop, startup AOF replay, and background expiration worker
• handler.py — Buffered socket reader, command executor, and AOF loader
• storage.py — Thread-safe Store class, expiration logic, and AOF writer
• test.py — Interactive CLI client