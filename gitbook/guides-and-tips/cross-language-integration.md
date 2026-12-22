# Cross-Language Integration (C, C++, Java, COBOL & Sidecar)

QuantaCipher's cryptographic core (`quantacipher-core`) is written in pure Rust with **no OpenSSL dependency**. While native packages are published for Rust, WebAssembly, TypeScript/JavaScript, and Python, applications written in **C, C++, Java, COBOL, Go, or legacy runtimes** can integrate through two production patterns.

---

## Option A: Local Sidecar Daemon (Unix Domain Socket / Loopback HTTP)

Run a lightweight Node.js or Rust sidecar process on the same host listening on a restricted Unix domain socket (e.g., `/var/run/quantacipher.sock`, `chmod 600`). Your C, Java, or COBOL application sends local requests over the socket; all post-quantum key encapsulation, signing, and re-wrapping execute inside the sidecar's memory, and only sealed ciphertexts ever leave the host.

**When to use:**
* Existing enterprise monoliths, Java/Spring services, or COBOL/CICS batch jobs where adding a native `.so` build step is undesirable.
* Clean process isolation between application code and cryptographic key memory.

---

## Option B: Direct C-ABI Shared Library (`libquantacipher_core.so`)

Compile `quantacipher-core` as a `cdylib` shared library (or static archive `.a`) exposing `extern "C"` functions with `cbindgen`-compatible headers:

* **C / C++:** Link `-lquantacipher_core` directly and call the C-ABI wrappers for key generation, `vault_encrypt`, `secure_encrypt`, `secure_decrypt`, `sign`, `verify`, and `rewrap`.
* **Java / JVM:** Load `libquantacipher_core.so` via JNI or Java 22+ Foreign Function & Memory (FFM) API.
* **COBOL (GnuCOBOL / Enterprise COBOL):** Invoke the C-ABI entrypoints directly via `CALL "qc_encrypt_secure" USING ...`.

**When to use:**
* Ultra-low-latency / microsecond-level data paths (telecom 5G core NFs, payment switches, high-throughput queues) where IPC socket overhead is not acceptable.
