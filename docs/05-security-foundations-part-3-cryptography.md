# 05 Security Foundations - Part 3 of 4: Cryptography

[05 Security Foundations hub](./05-security-foundations.md) · **Part 3 of 4: Cryptography** · [Part 4](./05-security-foundations-part-4-protocols-audience-runbooks.md)

> Covers section 12: hashing, encryption, key exchange, signatures, certificates, post-quantum.

## Learning outcomes

By the end of this part you should be able to:

- Explain the difference between hashing, encryption, and encoding.
- Choose symmetric or asymmetric cryptography for a given task.
- Explain how TLS combines key exchange, certificates, and signatures.
- Describe the post-quantum migration and which algorithms it affects.

---

<a id="cryptography-basics"></a>

## 12. Basics of cryptography

Cryptography gives you confidentiality, integrity, authenticity, and a way to agree on keys over a hostile channel. It does not fix a missing authorization check, and it does not make a weak password strong.

| Concept | What it does | Example |
| --- | --- | --- |
| Hashing | One-way fixed-length digest; integrity check | SHA-256, SHA-3 |
| Salting | Random data added before hashing passwords | Defeats rainbow tables |
| Key exchange | Agree on a shared secret over an insecure channel | Diffie-Hellman, ECDHE |
| Symmetric encryption | Same key encrypts/decrypts; fast | AES-GCM, ChaCha20 |
| Asymmetric / public-key | Public key encrypts/verifies, private key decrypts/signs | RSA, ECC |
| Digital signature | Prove origin + integrity | Code signing, certs |
| PKI | Hierarchical system of CAs issuing and revoking certificates | TLS, code signing |
| Obfuscation | Hide intent, not secrecy | Packed malware, JS obfuscation (not encryption!) |

### Hashing

A **hash function** takes any input and returns a fixed-length output: SHA-256 always returns 32 bytes. It is deterministic and one-way. Three properties, in increasing difficulty:

- **Preimage resistance** - given a digest, you cannot find an input producing it.
- **Second-preimage resistance** - given one input, you cannot find a different input with the same digest.
- **Collision resistance** - you cannot find *any* two inputs with the same digest. Hardest, because of the birthday bound: collisions appear near 2^(n/2), so a 256-bit hash has about 128 bits of collision resistance.

**Avalanche** means a one-bit change produces a completely different digest:

```text
SHA-256("password") = 5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8
SHA-256("Password") = e7cf3ef4f17c3999a94f2c6f612e8a888e5b1026878e4e19398b23bd38ec221a
```

There is no visible relationship between the outputs, so you learn nothing from a digest except by guessing inputs. MD5 (Message-Digest algorithm 5) and SHA-1 are broken for collision resistance; do not use them where an attacker chooses the input.

### Password hashing: salt plus a slow KDF

If you store `SHA-256(password)`, two users with the same password get the same hash: the attacker sees who shares a password and matches one precomputed table against every row. A **salt** is random, unique per user, stored beside the hash and hashed with the password. It makes precomputation useless, because each user must be attacked separately. The salt is not secret.

Salting does not slow guessing. A **key derivation function (KDF)** does, by making each guess expensive in time and memory:

```text
stored = Argon2id(password, salt, parameters)
```

Now the arithmetic. An 8-character password from lowercase letters and digits has 36^8 ≈ 2.8 × 10^12 possibilities.

```text
Plain SHA-256, GPU cluster at ~10^10 guesses/s:
  2.8e12 / 1e10 ≈ 280 seconds

Argon2id tuned to ~100 ms and 64 MiB per guess. One hash on one core is about 10 guesses/s; an attacker runs many in parallel, and memory-hardness caps that parallelism at the memory they can afford. Assume an effective ~1,000 guesses/s (an assumption; measure your own parameters):
  2.8e12 / 1e3 ≈ 2.8e9 seconds ≈ 89 years
```

The numbers are illustrative; the ratio is the lesson. The KDF buys about seven orders of magnitude, and the memory cost prevents thousands of parallel guesses per GPU. Tune so one hash takes about 100 ms on your hardware, then raise it as hardware improves.

Add a **pepper** - a secret key outside the database - if you can protect it, so a database leak alone is not enough. bcrypt is acceptable and truncates at 72 bytes; scrypt and Argon2id are the modern choices. Never store plain SHA-256 of a password.

**Gotcha:** hashing is not encryption. You cannot recover the password, only reset it. A system that can show you your old password stores it reversibly, which is a finding.

### Symmetric encryption and modes

Symmetric encryption uses one key for both directions and is fast, which is why it does the bulk work in TLS and disk encryption. A block cipher encrypts fixed-size blocks; a **mode** turns that into a stream.

- **ECB** encrypts each block independently, so identical plaintext blocks give identical ciphertext blocks. Structure leaks. Do not use it.
- **CBC** XORs each block with the previous ciphertext and needs a random IV. It needs padding, and visible padding errors enable **padding oracle** attacks. It has no integrity, so it must be paired with a MAC (encrypt-then-MAC).
- **CTR** makes a stream: `keystream = E(key, nonce || counter)`, XOR with plaintext. Fast and parallel, but the nonce must never repeat under the same key.
- **GCM** is CTR plus GHASH (Galois Hash), an authentication tag over ciphertext and associated data. It is **AEAD** - authenticated encryption with associated data - giving confidentiality and integrity in one operation.

**Nonce reuse is fatal.** In CTR it reuses the keystream, so `C1 XOR C2 = P1 XOR P2` and the attacker recovers the XOR of two plaintexts, often enough to break both. In GCM it also lets the attacker recover the authentication subkey and forge valid messages. Use a 96-bit nonce that is random or strictly counted, and rotate keys before the counter space runs out.

Rules: use an AEAD (AES-GCM, ChaCha20-Poly1305), never invent a construction, generate nonces with a CSPRNG (Cryptographically Secure Pseudorandom Number Generator), keep keys in a KMS or HSM rather than a config file.

**The modes side by side:**

| Mode | Structure | Parallel | Integrity | Nonce or IV rule | Use |
| --- | --- | --- | --- | --- | --- |
| ECB | Each block independent | Yes | None | None | Never: identical blocks leak structure |
| CBC | Each block XORed with previous ciphertext | Decrypt only | None (needs a MAC) | Random IV | Legacy; padding oracles apply |
| CTR | Keystream from `E(key, nonce, counter)` XOR plaintext | Yes | None (needs a MAC) | Never repeat a nonce | Building block |
| GCM | CTR plus GHASH authentication tag | Yes | Yes (AEAD) | Never repeat a 96-bit nonce | Default choice |

### Asymmetric encryption and the trapdoor

Asymmetric cryptography uses a key pair: what one key does, the other undoes. Security rests on a **trapdoor** - easy one way, infeasible in reverse without the secret.

- **RSA:** multiplying two large primes is easy; factoring the product is hard.
- **ECC:** the discrete logarithm problem on an elliptic curve. A 256-bit ECC key is roughly equivalent to a 3072-bit RSA key.

Encrypt to the public key and only the private key decrypts. Sign with the private key and anyone with the public key verifies. These operations are roughly a thousand times slower than AES, so they are used for key exchange and signatures, not bulk data: TLS agrees a symmetric key asymmetrically, then uses AES or ChaCha20.

**Gotcha:** "encrypt with the private key" describes signing, not encryption - anyone can decrypt with the public key, so it gives no confidentiality. RSA also needs proper padding (OAEP for encryption, PSS for signatures); textbook RSA is malleable.

### Diffie-Hellman and forward secrecy

Diffie-Hellman lets two parties agree on a shared secret while an observer sees everything exchanged. The paint analogy: Alice and Bob each pick a private color, mix it into a shared public color, and exchange the mixtures. An observer cannot unmix them, but both produce the same final color. The analogy breaks because real DH works in a finite group, and the exchange alone does **not** authenticate the parties - an active attacker in the middle can run two separate exchanges.

A small numeric version with public prime `p = 23` and generator `g = 5`:

```text
Alice picks a = 6   -> A = 5^6  mod 23 = 8
Bob   picks b = 15  -> B = 5^15 mod 23 = 19

Alice computes B^a mod 23 = 19^6 mod 23 = 2
Bob   computes A^b mod 23 = 8^15 mod 23 = 2
```

Both arrive at 2. The attacker sees 5, 23, 8, and 19; recovering `a` from 8 is a discrete logarithm - trivial at this size, infeasible with a 2048-bit group.

**Forward secrecy** comes from making the DH keys **ephemeral** - a fresh pair per session, discarded after (ECDHE in TLS). The server's long-term key only signs the exchange, so if it is stolen next year, recorded sessions stay unreadable because the session keys no longer exist. With static RSA key transport, one stolen key decrypts every recorded session it protected.

**The exchange with the numbers:**

```mermaid
sequenceDiagram
    participant A as Alice
    participant E as Eve (observer)
    participant B as Bob
    Note over A,B: Public: p = 23, g = 5
    A->>E: A = 5^6 mod 23 = 8
    E->>B: 8
    B->>E: B = 5^15 mod 23 = 19
    E->>A: 19
    Note over A: 19^6 mod 23 = 2
    Note over B: 8^15 mod 23 = 2
    Note over E: Sees 5, 23, 8, 19 and cannot compute 2
```

### Digital signatures

```text
signature = Sign(private_key, SHA-256(message))
verify    = Verify(public_key, signature, SHA-256(message))
```

A signature proves **integrity** (the message was not altered) and **origin** (the signer held the private key), which supports non-repudiation. It does not prove intent, or *when* unless timestamped, and it provides no confidentiality. It also does not prove the key was not stolen.

### Certificates and the chain

A certificate binds a public key to an identity, signed by a **certificate authority**. Validation is a sequence, and skipping any step is a real vulnerability. The steps, in order, are in [03 part 5](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md) (chain of trust).

Common failures: an expired certificate, a name mismatch after a load balancer change, a missing intermediate that works only in the browser that cached it, and a self-signed certificate waved through "just for now."

**PKI in one sentence:** a CA signs a certificate saying "this public key belongs to this name"; your device trusts the CA and checks the chain, hostname, validity, and revocation. See [SSL/TLS basics](./03-networking-knowledge-part-5-handshakes-storage-troubleshooting.md).

Obfuscation (minified JavaScript, packed binaries, base64 strings) hides code but has no key, so anyone who knows the scheme can reverse it. Base64 is encoding, not encryption. Protect secrets with a secret manager.

### What to use for what

| Need | Primitive | Concrete choice |
| --- | --- | --- |
| Store user passwords | Salted, slow KDF | Argon2id (bcrypt, scrypt acceptable) |
| Encrypt data at rest | AEAD | AES-256-GCM |
| Encrypt data in transit | TLS 1.3 | ECDHE + AEAD |
| Prove a file was not altered | Hash | SHA-256 |
| Prove who published a file | Signature | Ed25519, ECDSA P-256, RSA-PSS |
| Share a secret over the internet | Public-key encryption or ECDH | X25519, RSA-OAEP |
| Verify a website's identity | PKI + TLS | Certificate chain validation |
| Compare two secrets safely | Constant-time comparison | `hmac.compare_digest` |
| Hide a value from casual reading | Do not | Use a secret manager |

---

## Key management lifecycle

*Concept only: no lab. Read it once, then apply it in your own lab or project.*

A key is only as safe as the process around it. Every key goes through the same stages:

1. **Generate** with a cryptographically secure random source, in an HSM or a managed key service where you can.
2. **Store** so that only the services that need it can read it, with access logged.
3. **Use** for one purpose. A signing key should not also encrypt data.
4. **Rotate** on a schedule and after any suspected exposure. Keep the old key long enough to decrypt data still in storage.
5. **Revoke** when a key is lost, shared, or its owner leaves, and confirm that the revocation reached every system that trusts it.
6. **Destroy** the copies you no longer need, and record that you did.

Most real key incidents come from stages 2 and 4: a key in a repository, or a key that was never rotated because nobody knew who owned it.

## Post-quantum transition

A large quantum computer running Shor's algorithm (efficient factoring and discrete logarithms) would break RSA and elliptic-curve key exchange and signatures. Symmetric ciphers and hashes are weakened by Grover's algorithm (a quadratic speedup for brute-force search) but remain usable with larger keys (AES-256, SHA-256 or better). NIST published its first post-quantum standards in August 2024: FIPS (Federal Information Processing Standards) 203 (ML-KEM, key encapsulation), FIPS 204 (ML-DSA, signatures), and FIPS 205 (SLH-DSA, hash-based signatures).

The near-term risk is "harvest now, decrypt later": traffic recorded today with long-lived secrets can be decrypted once a capable machine exists. Actions: inventory where long-lived confidentiality matters, prefer hybrid key exchange (a classical curve plus ML-KEM) where your TLS stack supports it, and track vendor support. Whether a cryptographically relevant quantum computer exists is an empirical question that changes over time; check current expert estimates rather than relying on this guide's date.
