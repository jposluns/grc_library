# Approved Key-Agreement Protocols Register

**Document Title:** Approved Key-Agreement Protocols Register\
**Document Type:** Register\
**Version:** 0.3.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Chief Information Security Officer\
**Related Documents:** [`security/procedure-cryptographic-key-operations.md`](procedure-cryptographic-key-operations.md), [`security/framework-cryptographic-key-lifecycle.md`](framework-cryptographic-key-lifecycle.md), [`security/policy-encryption-and-key-management.md`](policy-encryption-and-key-management.md), [`operations/register-asset-inventory.md`](../operations/register-asset-inventory.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon approval, withdrawal, or material change of a listed protocol\
**Repository Path:** [`security/register-approved-key-agreement-protocols.md`](register-approved-key-agreement-protocols.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## Purpose

This register lists the protocols that may be approved protocols, within which the ephemeral key-agreement key exemptions in the [Cryptographic Key Operations Procedure](procedure-cryptographic-key-operations.md) and the [Cryptographic Key Lifecycle Management Framework](framework-cryptographic-key-lifecycle.md) apply. A protocol is an approved protocol only when it is listed here and the adopting organization's Security Architecture has recorded the date and reference of its approval in the protocol's row; until then the exemptions do not apply to it. For each protocol, the register also records the one-time CISO approval that the procedure, section 4.3, requires before the protocol is used for ephemeral key-agreement keys on a high-sensitivity system. The register records these approvals; it does not restate the rules for ephemeral key-agreement keys, which the procedure holds.

---

## Scope

The register covers protocols in which peers agree keys through an ephemeral key agreement. Listing a protocol does not approve any algorithm, key length, or cipher suite; those remain governed by the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) and the framework, section 2. This also holds for finite-field Diffie-Hellman (DH, DHE), which the rows for TLS 1.3, SSH 2.0, and IPsec with IKEv2 name: no approval is recorded for it, and the Key exchange row in section 7 of the [Developer Security Requirements](../dev-security/standard-developer-security-requirements.md) does not allow it.

---

## Register fields

| Field | Description |
| --- | --- |
| **Protocol** | Protocol name and version |
| **Ephemeral key agreement** | The key-agreement mechanism within the protocol to which the exemptions apply |
| **Security Architecture approval** | Date and reference of the Security Architecture approval |
| **CISO approval for high-sensitivity systems** | Date and reference of the one-time CISO approval under the procedure, section 4.3, or "Not approved" |
| **Last reviewed** | Date of the most recent review of the entry |

---

## Listed protocols

| Protocol | Ephemeral key agreement | Security Architecture approval | CISO approval for high-sensitivity systems | Last reviewed |
| --- | --- | --- | --- | --- |
| TLS 1.3 | ECDHE or DHE key exchange in the handshake | Seed entry; no approval recorded yet | Not approved | To be recorded |
| TLS 1.3 with hybrid ML-KEM key agreement (recommended for the post-quantum transition) | Hybrid key exchange in the handshake combining an ECDHE or X25519 ephemeral key agreement (The X25519 specification is not held in the reference base; confirm X25519 against its specification before treating this reference as verified.) <!-- ref-absence: X25519 --> with an ML-KEM encapsulation under the key combiner rule of the Target PQC algorithms section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md), for example the X25519MLKEM768 hybrid group, which RFC 10024 (Standards Track, August 2026) defines for TLS 1.3 and which the TLS Supported Groups registry entry recorded in RFC 10024 marks as Recommended (RFC 10024 is not held in the reference base <!-- ref-absence: RFC 10024 -->). The ML-KEM parameter set follows the tier rule of the roadmap's Parameter sets and NIST security categories section, and the roadmap's ISM applicability limits govern a system bound by the Australian ISM (June 2025); this register names no hybrid group for the higher tier, so an adopter records the group it approves with its own source. RFC 10024 obsoletes the pre-standard X25519Kyber768Draft00 and SecP256r1Kyber768Draft00 code points. Where CNSSP 15 or NSA CNSA 2.0 requirements apply, the CNSA 2.0 applicability paragraph of the roadmap governs. | Seed entry; no approval recorded yet | Not approved | To be recorded |
| SSH 2.0 | ECDH or DH key exchange in the transport layer | Seed entry; no approval recorded yet | Not approved | To be recorded |
| IPsec with IKEv2 | Ephemeral ECDH or DH key exchange in Internet Key Exchange version 2 (IKEv2), with forward secrecy, under the conditions of the In Transit row in section 4 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) | Seed entry; no approval recorded yet | Not approved | To be recorded |

---

## Governance and maintenance

Security Architecture maintains the entries in this register. Apart from the seed entries, it adds a protocol only after approving it and removes a protocol when it withdraws the approval; a removed protocol is no longer an approved protocol. The CISO's one-time approval for high-sensitivity systems is recorded in the protocol's row. The procedure, section 4.3, defines a high-sensitivity system. The seed entries are the library's baseline: an adopting organization's Security Architecture confirms or removes each one and records its approval. A seed entry becomes an approved protocol only when the date and reference of that approval are recorded in its row; until then the ephemeral key-agreement key exemptions do not apply to it. Internal Audit may use this register as evidence when it audits key operation logs.

---

## Limitations

This is organization-neutral library content and reproduces no external control text. The register records approvals; the Cryptographic Key Operations Procedure holds the rules that the approvals enable, and the policy and framework hold the algorithm requirements.

---

**End of Document**
