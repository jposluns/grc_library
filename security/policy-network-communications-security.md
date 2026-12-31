# Network Communications Security Policy

**Document Title:** Network Communications Security Policy\
**Document Type:** Policy\
**Version:** 1.6.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`security/policy-information-security.md`](policy-information-security.md), [`security/standard-logging-and-monitoring.md`](standard-logging-and-monitoring.md), [`security/policy-encryption-and-key-management.md`](policy-encryption-and-key-management.md), [`operations/procedure-change-management-and-configuration-control.md`](../operations/procedure-change-management-and-configuration-control.md), [`resilience/procedure-security-incident-reporting-and-escalation.md`](../resilience/procedure-security-incident-reporting-and-escalation.md), [`supply-chain/framework-supplier-and-cloud-governance.md`](../supply-chain/framework-supplier-and-cloud-governance.md), [`security/roadmap-post-quantum-cryptography.md`](roadmap-post-quantum-cryptography.md)\
**Classification:** Public\
**Category:** Information Security\
**Review Frequency:** Annual and upon material network, architecture, or regulatory change\
**Repository Path:** [`security/policy-network-communications-security.md`](policy-network-communications-security.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This policy defines the technical and procedural controls for securing organizational networks across on-premise, cloud, and hybrid environments.

It establishes requirements for network segmentation, firewall configuration, intrusion detection and prevention, and secure connectivity, ensuring protection of corporate and cloud networks. Sector-specific overlays (for example, BASC for trade and logistics networks) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

---

## 2. Scope

1. Applies to all networks, connections, and communication channels that transmit or store organizational data.
2. Covers:
 - Corporate LAN, WAN, and VPN infrastructure.
 - Cloud and virtualized networks.
 - Wireless, remote, and partner connectivity.
3. Applies to all employees, contractors, and third parties who connect to corporate or third-party certified networks.
4. Encompasses both internal traffic and external connectivity to partners, customers, and authorities.
5. Sector-specific scope extensions (for example, BASC logistics, customs, and cargo networks) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

---

## 3. Governance and accountability

| Role | Responsibility |
| --- | --- |
| **Chief Information Security Officer (CISO)** | Owns network security strategy, policy enforcement, and monitoring of networks. |
| **Chief Information Officer (CIO)** | Provides resources and strategic oversight for network infrastructure and architecture. |
| **Network Security Manager** | Implements segmentation, firewall, VPN, and IDS/IPS configurations. |
| **Security Operations Centre (SOC)** | Monitors traffic, alerts, and anomalies using SIEM and AI-assisted analytics. |
| **System and Application Owners** | Validate that network configurations support required data classifications and encryption levels. |
| **Internal Audit** | Performs periodic verification of firewall and segmentation effectiveness across enterprise environments and any sector-programme environments the organization participates in. |

Sector-conditional roles (for example, a sector-conditional compliance role that oversees customs-security and cargo-integrity controls for BASC-certified networks) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

---

## 4. Network segmentation and architecture

4.1 The network must be segmented into zones based on business function, sensitivity, and regulatory requirements. Sector-programme zones (for example, BASC customs and logistics segments) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

4.2 Segmentation must isolate:
- Corporate systems.
- AI and analytics environments.
- Public-facing services and DMZ.
- Production systems.
- Administration of the network and systems, reached only from administrator workstations.
- Sector-programme systems (where the organization participates in a covered programme, per the relevant sector annex).

4.3 Inter-zone communication must be restricted and logged, requiring explicit access rules approved by the CISO.

4.4 The zones, and who may enter them, follow section 4 of the [Network Security and Segmentation Standard](../operations/standard-network-security-and-segmentation.md). Network devices are configured to the CIS Benchmark for the device or, where there is none, to the secure settings of the vendor. The zones are reviewed at least once a year, after a large change of the network, and after an incident in which somebody moved between zones or could have done so.

---

## 5. Firewall and perimeter security

5.1 All perimeter gateways must enforce deny-by-default rules and allow only approved, documented traffic. Each rule has a business reason, a named owner, and a review at least once a year (section 5.2 of the [Network Security and Segmentation Standard](../operations/standard-network-security-and-segmentation.md)).

5.2 Firewalls must support stateful inspection, intrusion prevention, and content filtering.

5.3 Configuration changes must be approved through change-management workflows per the Change Management and Configuration Control Procedure.

5.4 Sector-programme communication channels (for example, customs EDI and customs API gateways where the organization participates in BASC) must be secured per the relevant sector annex's requirements (typically TLS 1.3 or stronger with validated PKI certificates); see [`compliance/`](../compliance/).

5.5 Firewall configurations for sector-programme operations must include the logging policies stated by the relevant sector annex.

---

## 6. Intrusion detection, prevention, and monitoring

6.1 IDS and IPS systems must monitor all network traffic and integrate with the central SIEM.

6.2 SOC must triage and investigate alerts on the severity-tiered service levels defined in the [Security Monitoring and Alert Management Procedure](../operations/procedure-security-monitoring-and-alert-management.md): critical within 15 minutes, high within 1 hour, and medium by the same business day.

6.3 Sector-programme networks (for example, BASC logistics and customs networks where the organization participates in BASC) must have the additional intrusion-detection sensors and retention periods stated by the relevant sector annex; see [`compliance/`](../compliance/).

---

## 7. Secure connectivity and remote access

7.1 All remote connections must use VPN or Zero-Trust Network Access (ZTNA) solutions enforcing device health, MFA, and continuous session validation. There is one exception: without them, staff may open Public, Controlled, and Internal data in the organization's cloud services, from a network that is neither public nor untrusted, on a compliant managed device or, from a personal device, as section 8 of the [Remote Working Security Standard](standard-remote-working-security.md) and the [BYOD Policy](policy-byod.md) allow. Confidential and Restricted data, on-premises systems, sensitive databases, and administrative access always need VPN or ZTNA (sections 5.1, 5.2, and 7.1 of that standard).

7.2 Direct remote access to networks operating under a sector programme, where the organization applies elevated authorization (for example, BASC trade or customs networks where the organization participates in BASC), is prohibited unless authorized in writing by the CISO and the sector-conditional role defined by the relevant sector annex; see [`compliance/`](../compliance/). For a vendor in an operational-technology network, section 8.1 of the [Network Security and Segmentation Standard](../operations/standard-network-security-and-segmentation.md) says who approves.

7.3 Partner and supplier connections must be isolated using virtual network peering, firewalls, or secure APIs. Each connection is approved. It is reviewed at least once a year and ends with the business relationship; temporary access has a start date and an end date, and is reviewed before it is renewed (section 8.2 of the [Network Security and Segmentation Standard](../operations/standard-network-security-and-segmentation.md)).

7.4 Every office, also an ordinary one, must have at least this: the wireless network for staff uses WPA3-Enterprise encryption, and each person signs in personally, not with a shared password. Guests use a separate network that reaches nothing of the organization's. Wireless access points within sensitive operational facilities (for example, those covered by a sector programme such as BASC logistics or customs facilities) must use WPA3-Enterprise encryption and maintain logs for all authenticated sessions per the relevant sector annex; see [`compliance/`](../compliance/).

7.5 For each network service, of the organization or of a provider, its owner documents the security requirements and the service levels. IT Operations monitors both. For a provider, they stand in the contract.

---

## 8. Encryption and data protection

8.1 All network traffic must be encrypted with a protocol that the In Transit row in section 4 of the [Encryption and Key Management Policy](policy-encryption-and-key-management.md) allows: TLS 1.3 or stronger, SSH 2.0 or stronger, or IPsec under the conditions of that row. The row also names the rule for machines that cannot use these protocols, and the only way to an exception for an old IPsec tunnel with IKEv1, group pre-shared keys, or 3DES. Post-quantum key exchange follows the hybrid position, the key combiner rule and the ISM applicability limits of the Target PQC algorithms section of the [Post-Quantum Cryptography Readiness Roadmap](roadmap-post-quantum-cryptography.md). The [Approved Key-Agreement Protocols Register](register-approved-key-agreement-protocols.md) lists key-agreement protocols. It holds only seed entries so far, and a protocol counts as approved there only once its approval is recorded in its row. A wireless link follows rule 7.4 where that rule applies, and the traffic over the link follows this rule 8.1.

8.2 Cryptographic controls must follow the Encryption and Key Management Policy.

8.3 Where the organization participates in a sector programme that mandates additional cryptographic controls for customs communications (for example, programme-specific PKI or digital-certificate requirements), the corresponding sector annex states the additional requirements, key custody, and routing controls; see [`compliance/`](../compliance/).

---

## 9. AI-assisted network defence

9.1 AI analytics must continuously evaluate traffic for anomaly detection, drift patterns, or suspicious behaviour consistent with adversarial AI attacks.

9.2 AI tools must produce explainable results for all autonomous actions and integrate with SOC dashboards.

9.3 AI-driven alerts involving sector-programme networks (for example, BASC trade or customs networks where the organization participates in BASC) must be labelled according to the sector annex's classification scheme and, once the triage of the SOC (rule 6.2) has confirmed them, escalated to the sector-conditional role defined by the annex for verification; see [`compliance/`](../compliance/).

---

## 10. Sector-programme network security overlays

Where the organization participates in a sector programme that imposes additional network-security controls for trade and logistics networks (for example, perimeter monitoring, cargo and seal-integrity controls, customs-document integrity verification, and digital-certificate controls for customs communications), the corresponding sector annex defines the additional control requirements, audit cadence, and incident-response timeframes. See [`compliance/`](../compliance/) for the sector annex applicable to the organization's covered programmes.

---

## 11. Monitoring, testing, and continuous improvement

11.1 The SOC must continuously monitor performance, intrusion alerts, and access logs.

11.2 Penetration tests must occur at least annually, and vulnerability scans as often as section 1.2 of the [Vulnerability Management Procedure](procedure-vulnerability-management.md) sets; sector-programme inspections occur at the cadence stated in the relevant sector annex. The internal penetration test also checks that the zones hold.

11.3 Quarterly reviews must validate ZTNA configuration effectiveness.

11.4 Lessons learned and audit findings feed into the Continuous Improvement programme and CAPA process.

---

## 12. Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| ISO/IEC 27033-1:2015 | Overview and concepts | Network architecture, segmentation, secure connectivity |
| ISO/IEC 27001:2022 | A.8.20 to 22: Networks security, security of network services, segregation of networks | Network security policy obligations |
| ISO/IEC 27032:2023 | Cybersecurity - Guidelines for Internet security | Internet and network security guidance |
| COBIT 2019 | APO13.01, DSS05.02 | Network security governance and service management |
| NIST SP 800-207 | Zero Trust Architecture | ZTNA principles, continuous validation |
| NIST SP 800-215 | Guide to a Secure Enterprise Network Landscape (§4.4, §§5.1-5.2) | Device-aware access, microsegmentation, and software-defined perimeter |
| CSA CCM v4.1 | I&S-03: Network Security; I&S-09: Network Defense | Monitoring, encryption, and restriction of communications between environments |
| EU NIS 2 Directive (Directive (EU) 2022/2555) | Article 21(2), points (h) and (j) | Cryptography and, where appropriate, encryption; multi-factor or continuous authentication and secured communications: measures of essential and important entities |

Sector-specific framework alignments (for example, the applicable BASC International Security Standard (6.0.2 or 6.0.3, section 5), WCO SAFE Framework (2025 edition), and ISO 28000:2022 supply-chain security management for trade and customs contexts) apply where the organization participates in a covered sector programme; see [`compliance/`](../compliance/).

---

**End of Document**
