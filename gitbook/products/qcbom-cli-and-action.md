# Offline `qcbom` Engine, `.lic` Licensing & GitHub Action

QuantaCipher provides both an air-gapped compiled CBOM engine (`qcbom`) and an open-source Apache-2.0 GitHub Action (`quantacipher-action`) for CI/CD pull-request gating.

---

## 1. How the `qcbom` Binary Works

`qcbom` is a compiled Rust binary built on:
* **7 Tree-sitter AST grammars:** C/C++, C#, Go, Java, JavaScript/TypeScript, Python, and Rust.
* **Package manifest parsers:** npm/yarn/pnpm, PyPI (`requirements.txt`, `pyproject.toml`), Cargo, Go (`go.mod`), Maven/Gradle.
* **Binary & X.509 sensors:** `goblin` ELF/PE symbol scanning (`.so`, `.dll`, `.exe`, `.node`, `.dylib`) and `x509-parser` PEM/CRT/KEY inspection.

It runs **100% offline** with zero outbound network calls.

### Basic Scan (CycloneDX 1.6 CBOM)

```bash
qcbom scan . --format cdx16 --output cbom.json
```

---

## 2. Offline `.lic` Licensing

For air-gapped environments and CI/CD runners, `qcbom` uses **asymmetric Ed25519 signed licence files** (`qc_lic_...`):
* The verifying public key is compiled directly into the `qcbom` binary.
* Each `.lic` file encodes the organization name, tier, unique licence ID, enabled features, and an expiration timestamp (e.g., 90 days for Early Access, 1 year for Enterprise).
* Verification runs locally in under 0.1 ms with **zero internet access or phone-home**.

### Providing Your Licence
Pass the `.lic` file or token using any of these three methods:
1. CLI flag: `--license /path/to/qcbom.lic`
2. Environment variable (recommended for CI/CD secrets): `export QCBOM_LICENSE="qc_lic_..."`
3. Default file path: `~/.qcbom/license.key`

### Inspecting Licence Metadata

```bash
qcbom license-info --license /path/to/qcbom.lic
```

### Enterprise CI/CD Gate & SARIF 2.1.0 Output

With a valid `.lic` file or `QCBOM_LICENSE`, `qcbom` emits SARIF 2.1.0 for GitHub Code Scanning and enforces build gates:

```bash
qcbom scan . \
  --format cdx16 \
  --output cbom.json \
  --sarif quantacipher.sarif \
  --fail-on vulnerable \
  --max-vulnerable 0 \
  --license "$QCBOM_LICENSE"
```

---

## 3. GitHub Action (`quantacipher-action`)

`quantacipher-action` is an open-source (**Apache-2.0**) composite wrapper in `quantalabss/quantacipher`:

```yaml
name: QuantaCipher Crypto Gate
on: [pull_request]
jobs:
  crypto-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: quantalabss/quantacipher/quantacipher-action@main
        with:
          fail-on: vulnerable
          sarif-file: quantacipher.sarif
          cbom-file: quantacipher-cbom.json
          license: ${{ secrets.QCBOM_LICENSE }}
          # Optional: upload CBOM to your hosted QuantaCipher Insight workspace
          api-key: ${{ secrets.QUANTACIPHER_API_KEY }}
```

For air-gapped self-hosted runners, set `qcbom-bin: /usr/local/bin/qcbom` and omit `api-key` so zero outbound requests are made.
