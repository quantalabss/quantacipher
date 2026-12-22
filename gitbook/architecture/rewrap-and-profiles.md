# Key Re-Wrapping, Security Profiles & Downgrade Protection

QuantaCipher provides envelope-level cryptographic agility on top of its pure-Rust post-quantum primitives (`quantacipher-core`). Instead of hardcoding a single algorithm or key size into your database records, every ciphertext carries a versioned envelope header (`QZ_VAULT_V2:`, `QZ_SECURE_V2:`, or `QZ_TRUE_PQC_KEM:`) that supports policy enforcement and non-destructive re-wrapping.

---

## 1. Security Profiles

| Profile | KEM / Encapsulation | Symmetric Cipher | NIST Level |
| :--- | :--- | :--- | :--- |
| `balanced` | `ML-KEM-768` (FIPS 203) | `AES-256-GCM` | Level 3 |
| `hybrid` | `X-Wing` (`X25519 + ML-KEM-768`) | `AES-256-GCM` | Level 3 + Classical ECDH |
| `high` | `ML-KEM-1024` (FIPS 203) | `AES-256-GCM` | Level 5 |

---

## 2. Downgrade Protection (`SecurityPolicy`)

During decryption or verification, you can enforce a minimum security policy (`minLevel`, `rejectLegacy`) so legacy `V1` envelopes or weaker profiles are rejected deterministically before payload processing.

```typescript
import { QuantaCipher, SecurityProfile } from '@quantalabss/quantacipher-sdk';

const qc = new QuantaCipher({
  apiKey: process.env.QUANTACIPHER_API_KEY!,
  profile: SecurityProfile.Hybrid,
  policy: { minLevel: 3, rejectLegacy: true },
});
```

---

## 3. Non-Destructive Ciphertext Re-Wrapping

When rotating keys or upgrading stored ciphertexts (e.g., from `ML-KEM-768` to `ML-KEM-1024` or `X-Wing`), `rewrapSecure` and `rewrapVault` re-encapsulate the envelope locally in client memory without transmitting plaintext to any gateway.

### TypeScript / JavaScript

```typescript
// Re-wrap a Secure Mode ciphertext to a new keypair / profile
const report = qc.rewrapSecureReport(ciphertext, oldPrivateKey, newPublicKey);
// report.ciphertext -> newly wrapped envelope
// report.fromAlgorithm / report.toAlgorithm -> migration audit metadata
```

### Python

```python
from quantacipher import rewrap_secure, rewrap_vault

# Re-wrap a Secure Mode ciphertext locally
new_ct = rewrap_secure(ciphertext, old_private_key, new_public_key, profile="high")

# Re-wrap a Vault Mode ciphertext to a target security profile
upgraded_vault = rewrap_vault(vault_ciphertext, profile="high")
```
