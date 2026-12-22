import time
import requests
import _quantacipher_core

def generate_keypair():
    """Generates a Kyber-1024 keypair (raw core function)"""
    return _quantacipher_core.generate_keypair()

def vault_encrypt(plaintext: str) -> str:
    """Encrypts in vault mode (raw core function)"""
    return _quantacipher_core.vault_encrypt(plaintext)

def secure_encrypt(plaintext: str, public_key_b64: str) -> str:
    """Encrypts in secure mode (raw core function)"""
    return _quantacipher_core.secure_encrypt(plaintext, public_key_b64)

def secure_decrypt(ciphertext_payload: str, private_key_b64: str) -> str:
    """Decrypts secure mode payload (raw core function)"""
    return _quantacipher_core.secure_decrypt(ciphertext_payload, private_key_b64)

def get_version() -> str:
    return _quantacipher_core.get_version()

def rewrap_secure(ciphertext_payload: str, old_private_key_b64: str, new_public_key_b64: str, profile: str = None) -> str:
    """Re-wraps a secure ciphertext to a new keypair or security profile locally."""
    return _quantacipher_core.rewrap_secure(ciphertext_payload, old_private_key_b64, new_public_key_b64, profile)

def rewrap_vault(ciphertext_payload: str, profile: str = None) -> str:
    """Re-wraps a vault ciphertext to a target security profile locally."""
    return _quantacipher_core.rewrap_vault(ciphertext_payload, profile)

def generate_signing_keypair(algorithm: str = None) -> dict:
    """Generates a post-quantum signing keypair (ML-DSA-44/65/87, Falcon-512, or Hybrid)."""
    return _quantacipher_core.generate_signing_keypair(algorithm)

def sign_payload(payload: bytes, private_key_b64: str, algorithm: str = None) -> dict:
    """Signs raw bytes locally and returns a SignatureEnvelope dict."""
    return _quantacipher_core.sign_payload(payload, private_key_b64, algorithm)

def verify_signature(payload: bytes, signature: dict, public_key_b64: str) -> bool:
    """Verifies a SignatureEnvelope dict against raw bytes and public key locally."""
    return _quantacipher_core.verify_signature(payload, signature, public_key_b64)


class QuantaCipherSign:
    """Local post-quantum signing and verification helper."""

    @staticmethod
    def generate_keypair(algorithm: str = None) -> dict:
        return generate_signing_keypair(algorithm)

    @staticmethod
    def sign(payload: bytes, private_key_b64: str, algorithm: str = None) -> dict:
        return sign_payload(payload, private_key_b64, algorithm)

    @staticmethod
    def verify(payload: bytes, signature: dict, public_key_b64: str) -> bool:
        return verify_signature(payload, signature, public_key_b64)

class QuantaCipher:
    """
    QuantaCipher SDK Client
    Provides zero-trust encryption and automatic Gateway integration.
    """
    def __init__(self, api_key: str, gateway_url: str = 'https://quantacipher.com/api/v1/ingest'):
        if not gateway_url.startswith('https://') and not gateway_url.startswith('http://localhost') and not gateway_url.startswith('http://127.0.0.1'):
            raise ValueError("Gateway URL must be HTTPS in production environments.")
        self.api_key = api_key
        self.gateway_url = gateway_url

    def generate_keypair(self) -> dict:
        """
        Generates a Kyber-1024 keypair locally.
        The private key NEVER leaves this call.
        """
        return _quantacipher_core.generate_keypair()

    def encrypt_vault(self, plaintext: str) -> str:
        """
        VAULT MODE: Encrypts data using an ephemeral Kyber-1024 keypair locally.
        """
        print(f"[QuantaCipher SDK v{get_version()}] VAULT MODE: Sealing with ephemeral Kyber-1024...")
        return _quantacipher_core.vault_encrypt(plaintext)

    def vault_data(self, plaintext: str, metadata: dict = None) -> dict:
        """
        Encrypts in VAULT MODE and sends to the gateway.
        One-liner for permanent zero-trust sealing.
        """
        ciphertext = self.encrypt_vault(plaintext)
        return self.send_to_gateway(ciphertext, metadata)

    def encrypt_secure(self, plaintext: str, public_key_b64: str) -> str:
        """
        SECURE MODE: Encrypts data using the caller's Kyber public key locally.
        """
        print("[QuantaCipher SDK] SECURE MODE: Encrypting with user public key (Kyber-1024)...")
        return _quantacipher_core.secure_encrypt(plaintext, public_key_b64)

    def decrypt_secure(self, ciphertext_payload: str, private_key_b64: str) -> str:
        """
        SECURE MODE: Decrypts locally using the user's PRIVATE key.
        """
        print("[QuantaCipher SDK] SECURE MODE: Decrypting locally with user private key...")
        return _quantacipher_core.secure_decrypt(ciphertext_payload, private_key_b64)

    def secure_data(self, plaintext: str, public_key_b64: str, metadata: dict = None) -> dict:
        """
        Encrypts in SECURE MODE and sends to the gateway.
        Only the user (who holds private_key) can decrypt later.
        """
        ciphertext = self.encrypt_secure(plaintext, public_key_b64)
        return self.send_to_gateway(ciphertext, metadata)

    def rewrap_secure(self, ciphertext_payload: str, old_private_key_b64: str, new_public_key_b64: str, profile: str = None) -> str:
        """Re-wraps a secure ciphertext locally without exposing plaintext to the gateway."""
        return _quantacipher_core.rewrap_secure(ciphertext_payload, old_private_key_b64, new_public_key_b64, profile)

    def rewrap_vault(self, ciphertext_payload: str, profile: str = None) -> str:
        """Re-wraps a vault ciphertext to a target security profile locally."""
        return _quantacipher_core.rewrap_vault(ciphertext_payload, profile)

    def send_to_gateway(self, ciphertext: str, metadata: dict = None) -> dict:
        """
        Transmits the Kyber ciphertext to the Gateway to issue a cryptographic receipt.
        """
        if metadata is None:
            metadata = {}
        
        print(f"[QuantaCipher SDK] Tunneling to Gateway → {self.gateway_url}")
        headers = {
            'x-api-key': self.api_key,
            'Content-Type': 'application/json'
        }
        payload = {
            'ciphertext': ciphertext,
            'metadata': metadata,
            'timestamp': int(time.time() * 1000)
        }
        
        try:
            response = requests.post(self.gateway_url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            return data.get('receipt')
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP {response.status_code}"
            try:
                err_data = response.json()
                error_msg = err_data.get('error', err_data.get('message', error_msg))
            except Exception:
                pass
            raise Exception(f"QuantaCipher Gateway Error: {error_msg}")
        except Exception as e:
            raise Exception(f"QuantaCipher Network Error: {str(e)}")
