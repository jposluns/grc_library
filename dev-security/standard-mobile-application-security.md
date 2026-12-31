# Mobile Application Security Standard

**Document Title:** Mobile Application Security Standard\
**Document Type:** Standard\
**Version:** 1.4.0\
**Date:** 2026-12-31\
**Owner:** Chief Information Security Officer\
**Approving Authority:** Governance Library Maintainer\
**Related Documents:** [`dev-security/policy-secure-development-and-engineering.md`](policy-secure-development-and-engineering.md), [`dev-security/standard-developer-security-requirements.md`](standard-developer-security-requirements.md), [`dev-security/standard-software-composition-analysis.md`](standard-software-composition-analysis.md), [`dev-security/standard-api-security.md`](standard-api-security.md), [`security/policy-encryption-and-key-management.md`](../security/policy-encryption-and-key-management.md), [`security/standard-authentication-and-password-management.md`](../security/standard-authentication-and-password-management.md), [`security/standard-data-classification-and-handling.md`](../security/standard-data-classification-and-handling.md), [`security/standard-endpoint-hardening.md`](../security/standard-endpoint-hardening.md), [`privacy/policy-privacy-and-data-governance.md`](../privacy/policy-privacy-and-data-governance.md), [`privacy/framework-childrens-data.md`](../privacy/framework-childrens-data.md), [`security/policy-byod.md`](../security/policy-byod.md)\
**Classification:** Public\
**Category:** Developer Security\
**Review Frequency:** Annual and upon material change to mobile platforms, threat-pattern, or store-policy expectations\
**Repository Path:** [`dev-security/standard-mobile-application-security.md`](standard-mobile-application-security.md)\
**Confidentiality:** Public\
**License:** CC BY-SA 4.0

---

## 1. Purpose

This standard defines the security controls applied to mobile applications the organization develops, publishes, or significantly customizes. It covers iOS and Android applications; mobile-web is governed by the API security standard plus the web-application standards in the dev-security domain.

---

## 2. Scope

This standard applies to:

1. Native and cross-platform mobile applications published by the organization to public application stores.
2. Enterprise (in-house distributed) mobile applications.
3. Embedded SDKs distributed to other organizations for inclusion in their applications.
4. Mobile clients of internally-built backend services.

It does not cover the device-management posture for organizationally-issued devices (governed by the endpoint hardening standard) or BYOD posture (governed by the BYOD policy).

---

## 3. Platform alignment

The standard aligns to the OWASP Mobile Application Security Verification Standard (MASVS) v2. MASVS v2 has control groups and no verification levels. The levels are the MAS Testing Profiles of the OWASP Mobile Application Security Testing Guide (MASTG) v2, which also holds the tests for each profile.

| MAS Testing Profile | Purpose |
| --- | --- |
| MAS-L1 | Essential security; the baseline for every mobile application |
| MAS-L2 | Advanced security; extends MAS-L1 |
| MAS-R | Resilience against reverse engineering and tampering; comes on top of MAS-L1 or MAS-L2, never alone |
| MAS-P | Baseline privacy; for every application that handles personal or other sensitive data of its users |

The sensitivity tier of an application determines the profiles applied. The tier follows from the function of the application and from the highest class of data that it handles, in the classes of the [Data Classification and Handling Standard](../security/standard-data-classification-and-handling.md). Where the two lead to different tiers, the stricter tier applies.

| Sensitivity tier | Highest class of data | Testing profiles |
| --- | --- | --- |
| Tier 1: Critical (handles payment, regulated data, authentication, safety-critical functions) | Restricted | MAS-L2 plus MAS-R plus MAS-P |
| Tier 2: High (handles personal data; significant business function) | Confidential | MAS-L2 plus MAS-P |
| Tier 3: Standard (general consumer app) | Internal or Controlled | MAS-L1 |
| Tier 4: Low (information-only, no sensitive data) | Public | MAS-L1 |

An application that handles personal data is therefore at least in Tier 2.

---

## 4. Storage

| Control area | Requirement |
| --- | --- |
| Sensitive data at rest | Encrypted using platform key stores (iOS Keychain, Android Keystore); never in plain shared preferences, files, or databases. The encryption built into the device counts as encryption at rest only on a managed device that meets "Phones and tablets" in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md). On any other device, the application itself encrypts the data with a method that the At Rest row of that section allows |
| Class-conformant storage | iOS data protection classes selected appropriately (e.g. Complete Until First User Authentication); Android equivalent, with a method that the At Rest row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows |
| Caches and temporary files | No sensitive data in temporary or unencrypted caches; cache cleared on logout |
| Backup exclusion | Sensitive data excluded from cloud backup where the platform supports it; allow-list approach. A backup in a cloud needs its own protection, as "Phones and tablets" in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets. On a managed phone or tablet, organizational data that are excluded from the backup are synchronized instead, because that section allows no organizational data only on the device |
| Logs and crash reports | No sensitive data in logs; crash reporters configured to redact PII and credentials |
| Pasteboard and screenshots | Sensitive fields excluded from screenshots and pasteboard where the platform supports it |
| External storage | Personal data not written to shared or external storage |

---

## 5. Cryptography

| Control area | Requirement |
| --- | --- |
| Algorithm selection | Per the encryption policy; deprecated algorithms prohibited |
| Key generation | Hardware-backed where available (Secure Enclave, StrongBox) |
| Key storage | Platform key store only; for organizational data in a work application on a private device that nobody manages, only under the conditions of "Application on a device that nobody manages" in section 5 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md); no keys in code, resources, or shared storage |
| Random number generation | Platform-provided cryptographically secure RNG |
| Network cryptography | A protocol that the In Transit row in section 4 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) allows; for HTTP, TLS 1.3 (or stronger), with HTTPS enforced by ATS / Network Security Config |
| Certificate pinning | Implemented for Tier 1 and Tier 2 applications; backup pins and rotation plan documented |
| Custom cryptography | Prohibited; rely on platform and audited libraries |

---

## 6. Authentication and authorization

| Control area | Requirement |
| --- | --- |
| Authentication strength | Per the authentication standard; mobile clients support phishing-resistant authentication where the backend supports it |
| Local authentication | Biometric authentication (Face ID, Touch ID, Android BiometricPrompt) used for re-authentication, not as the sole credential |
| Session management | Tokens stored in the platform key store; refresh on use; revocation honoured |
| Step-up | Sensitive operations re-authenticate the user; biometric step-up acceptable for low-value steps, full authentication for high-value |
| Logout | Logout clears all session material; remote logout supported via push or platform-native mechanism |
| Multi-tenant separation | Where the application supports multiple accounts, accounts are isolated in storage and session |
| Out-of-band push for authentication | Push challenges include enough context to prevent push-fatigue confusion |

---

## 7. Network communication

| Control area | Requirement |
| --- | --- |
| HTTPS-only | iOS App Transport Security (ATS) and Android Network Security Configuration enforce HTTPS; exceptions documented |
| Backend API security | Per the API security standard |
| Domain restriction | Network requests restricted to declared backend domains |
| Backend attestation | Tier 1 and Tier 2 application backends require platform attestation (iOS App Attest and DeviceCheck; Android Play Integrity) for sensitive operations; attestation tokens short-lived; verified server-side against the platform's authoritative attestation service; replay protection enforced |
| WebView hardening | If WebView is used, JavaScript bridge restricted; URL allow-list applied; mixed content disabled |
| Third-party SDK network access | SDKs are inventoried and reviewed for their network behaviour |
| Offline operation | Sensitive operations require connectivity unless explicitly designed for offline; offline data follows the storage controls |

---

## 8. Platform interaction

| Control area | Requirement |
| --- | --- |
| Inter-application communication | Deep links validated; URL schemes authenticated; data shared via intents and extensions sanitized |
| Custom URL schemes and universal links | Authenticated where they trigger sensitive actions; replay-protected |
| App permissions | Minimum required; rationale shown to the user; never-asks-twice respected |
| Background execution | Sensitive operations not performed in the background without justification |
| Notifications | Sensitive content not visible on lock screen; rich notification content classification-aware |
| Clipboard | Sensitive data not auto-copied; pasteboard usage clearly indicated |
| Accessibility services | If used, scope minimized; rationale documented |
| Drag-and-drop | Sensitive content not draggable to other applications by default |

---

## 9. Code quality and reverse-engineering resistance

### 9.1 Code quality (MASVS-CODE)

Required for an application of every tier.

| Control area | Requirement |
| --- | --- |
| Platform version (MASVS-CODE-1) | The application requires an up-to-date version of the operating system; the minimum version is documented and is one for which the maker still supplies security patches |
| Application updates (MASVS-CODE-2) | The application has a mechanism for enforcing its updates; section 11 sets when a Tier 1 application must use it |
| Components (MASVS-CODE-3) | The application uses only software components without known vulnerabilities; the gates of the [Software Composition Analysis Standard](standard-software-composition-analysis.md) decide |
| Input (MASVS-CODE-4) | All untrusted input is validated and sanitized, also input from the interface, other applications, files, the network, and the bridge of section 15 |

### 9.2 Reverse-engineering resistance (MAS-R)

Required for Tier 1 applications; recommended for Tier 2.

| Control area | Requirement |
| --- | --- |
| Anti-tampering | Integrity checks on critical code paths; runtime detection of modification |
| Anti-debugging | Detection of attached debugger in production; behaviour-modification under detection |
| Root and jailbreak detection | Detection with graceful degradation; legitimate developer modes accommodated. For organizational data in a work application on a private device that nobody manages, the block that "Application on a device that nobody manages" in section 5 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md) sets applies instead, for an application of any tier |
| Obfuscation | Class, method, and string obfuscation in release builds; not as the sole defence |
| Hooking and frame-injection detection | Detection of common dynamic analysis tools |
| Emulator detection | Detection of common emulators; behaviour adjustment under detection |
| Anti-reversing native code | Symbol stripping; native-code anti-tamper for critical components |

Resilience controls reduce ease of attack; they do not replace fundamental security. Defence in depth applies.

---

## 10. Third-party SDKs

| Control area | Requirement |
| --- | --- |
| Inventory | All bundled SDKs inventoried with version, vendor, purpose, data accessed |
| Composition analysis and SBOM | Every build is scanned, and an SBOM is generated for every production build, SDKs and transitive dependencies included, as section 4 of the [Software Composition Analysis Standard](standard-software-composition-analysis.md) sets; its gates decide on the release |
| Supplier assessment | Per the supplier security and privacy assurance standard |
| Permission scope | SDK requests only the permissions necessary; broader permissions removed or replaced |
| Network behaviour | SDK network destinations monitored; unexpected destinations investigated |
| Update cadence | SDKs updated per the patch management procedure |
| Removal path | Each bundled SDK has a documented removal path if the supplier or its behaviour becomes unacceptable |
| Privacy disclosure | Per the privacy notice; app-store privacy labels accurately reflect SDK behaviour |

---

## 11. Store and distribution

| Control area | Requirement |
| --- | --- |
| App-store-specific posture | iOS App Store and Google Play policy compliance; per-store privacy labels accurate |
| Build signing | Production signing keys held in a hardware security module or a cloud key management service (section 5.3 of the [Encryption and Key Management Policy](../security/policy-encryption-and-key-management.md)), never in a secrets store alone; release signing privileged action |
| Enterprise distribution | Enterprise certificates managed with the same rigour as code-signing root keys |
| Update mechanism | Updates delivered via the store; no side-channel updates that bypass store review, and none through a framework over-the-air channel. Where an approved exception allows such a channel, every safeguard in the row "Over-the-air update integrity" of section 15 still applies |
| Forced upgrade | Tier 1 apps support forced upgrade for security-critical releases |
| Beta and TestFlight | Beta builds excluded from production data; testers are organization-managed |

---

## 12. Privacy

| Control area | Requirement |
| --- | --- |
| Data minimization (MASVS-PRIVACY-1) | The application asks only for the data, permissions, and resources that its function needs |
| Identification (MASVS-PRIVACY-2) | The application avoids identifying the user where its function does not need it; data that must be linked to a person are pseudonymized where possible ([Pseudonymization and Anonymization Standard](../privacy/standard-pseudonymization-and-anonymization.md)) |
| Transparency (MASVS-PRIVACY-3) | What the application collects, uses, and shares is told in the privacy notice and in the store labels, and both are true for every bundled SDK |
| User control (MASVS-PRIVACY-4) | The user can manage and delete their data and withdraw consent, as easily as it was given ([Consent Management Framework](../privacy/framework-consent-management.md); [Data Subject Rights Management Procedure](../privacy/procedure-data-subject-rights-management.md)) |
| Privacy notice | Per the privacy notice template |
| Just-in-time consent | Per the consent management framework; permission prompts include rationale |
| Children's data | Per the children's data framework; age gating and parental-consent flows where applicable |
| App-tracking-transparency / privacy permissions | iOS ATT and Android privacy controls respected; deceptive prompts prohibited |
| Identifiers | Advertising identifier use minimized; first-party identifiers used only with consent |
| ROPA | Mobile-app processing recorded |
| Cross-border transfer | Per the cross-border data flow register where backend or third-party SDKs transfer data internationally |

---

## 13. Testing

| Control area | Requirement |
| --- | --- |
| SAST | Static analysis with mobile-specific rules in CI, on every commit to a protected branch (section 9 of the [Developer Security Requirements](standard-developer-security-requirements.md)) |
| SCA | On every commit and every build, and weekly on a schedule (the same section) |
| DAST and MAST | Mobile Application Security Testing on the build of every release, urgent fixes included (statement 4.6.1 of the [Secure Development and Engineering Policy](policy-secure-development-and-engineering.md)); per OWASP MASTG |
| Penetration testing | For an application of every tier: before the first production release, then annually, and for major releases (section 9 of the [Developer Security Requirements](standard-developer-security-requirements.md)); per the penetration testing standard |
| Pre-release scanning | Store-pre-flight scanning; reproducible build verification where applicable |
| Adversarial evaluation | For applications consuming AI features, AI-specific tests per the AI red team report template |

---

## 14. Incident readiness

| Control area | Requirement |
| --- | --- |
| Telemetry | Crash and behaviour telemetry forwarded per the logging standard |
| Vulnerability disclosure | Per the security defect reporting path in SECURITY.md |
| Rapid response | Critical patches can be released through the standard store path within the regulatory window |
| Backend kill switch | Sensitive backend features can be remotely disabled where the mobile client supports it |
| Customer communication | Per the resilience programme communications |

---

## 15. Hybrid and cross-platform frameworks

Hybrid and cross-platform mobile frameworks (React Native, Flutter, .NET MAUI, Capacitor / Ionic) shift the layer at which controls are implemented across the native-platform / framework-runtime / JavaScript-or-Dart-layer boundary; they do not reduce the set of controls. §4 through §12 apply to all mobile applications regardless of framework choice. This section adds the framework-specific requirements that arise from the additional layer.

| Control area | Requirement |
| --- | --- |
| Secure storage delegation | Framework-provided storage primitives that wrap native key stores (`react-native-keychain`, `flutter_secure_storage`, MAUI `SecureStorage`, Capacitor secure-storage plugins) used for sensitive data; the framework's default key-value store (`AsyncStorage`, `@capacitor/preferences`, equivalent) prohibited for any data covered by §4 |
| JS or Dart bridge boundary | The bridge between native modules and the JS or Dart layer treated as a trust boundary; native modules validate all bridge inputs; the framework's eval-like APIs (where present) are not invoked on attacker-influenced strings |
| Native module review | Custom native modules reviewed for the same controls applied to fully-native code; framework-provided native modules treated as third-party SDKs per §10 |
| Debug-tooling exclusion | Framework-specific debug tools (React Native Flipper or react-native-debugger, Flutter Dart DevTools, MAUI hot reload, Capacitor or Ionic WebView inspector) excluded from release builds; the build process verifies exclusion |
| Over-the-air update integrity | Used only under an approved exception to the row "Update mechanism" of section 11. Framework over-the-air update channels (CodePush, EAS Update, Shorebird, Appflow Live Updates) deliver signed payloads only; signature verification non-bypassable; updates cannot modify native binary or grant capabilities the app did not have at install time |
| Content Security Policy in wrapped WebViews | For WebView-wrapped hybrid frameworks (Capacitor, Ionic, MAUI Blazor), CSP enforced inside the WebView; local resources allow-listed; `unsafe-inline` and `unsafe-eval` prohibited |
| Framework currency | Framework version is within the vendor's supported range; security patches applied per the patch management procedure; deprecated framework versions migrated within the vendor support window |
| Framework-specific build hardening | iOS and Android release builds include the framework's documented production-hardening settings (`enableHermes` plus minification on React Native, `--obfuscate --split-debug-info` on Flutter, `<Optimize>true</Optimize>` and ProGuard on MAUI, Capacitor production CSP) |

---

## 16. In-app purchases and receipt validation

Application stores (Apple App Store, Google Play, Microsoft Store) issue receipts cryptographically attesting that a purchase was completed. The application's backend validates every receipt before granting the corresponding entitlement.

| Control area | Requirement |
| --- | --- |
| Server-side validation | Every entitlement-granting receipt validated against the platform's authoritative validation service (Apple StoreKit server API, Google Play Developer API, Microsoft Store services); client-side validation alone is insufficient |
| Replay protection | Same receipt cannot be used to grant the same entitlement twice; backend stores transaction identifiers and rejects duplicates |
| Price-tier validation | Price tier of the purchase verified server-side against the published product catalogue; client-supplied price values ignored |
| Subscription state | Subscription receipts polled or webhooked at platform-recommended intervals; downgrades, refunds, grace-period transitions, and family-sharing changes reflected in the entitlement promptly |
| Environment routing | Sandbox endpoints accept sandbox receipts only; production endpoints accept production receipts only; cross-environment receipt acceptance prohibited |
| Refunds and chargebacks | Platform refund and chargeback notifications honoured; the entitlement is revoked within the platform-defined window |
| Restore-purchase flow | Restore-purchase capability verifies receipts against the original purchasing account; cross-account restores prohibited where the platform supports the constraint |
| Side-loaded or web-checkout paths | Purchase paths outside the store's purchasing mechanism follow a separate validation flow; this Section's rules apply to store-mediated purchases only |

---

## 17. Operating expectations

1. New mobile applications target MAS-L1 at minimum; tier classification determines whether MAS-L2, MAS-R, and MAS-P apply.
2. Annual review against the current MASVS and platform-store policy.
3. Third-party SDK inventory refreshed at every release.
4. Code-signing material treated as high-sensitivity per the cryptographic key lifecycle.
5. Backend attestation flows (App Attest, Play Integrity) for Tier 1 and Tier 2 apps verified annually against current platform documentation.
6. Framework currency for hybrid and cross-platform applications confirmed at each release: the framework version is within its vendor's supported range.
7. In-app-purchase receipt validation flow exercised in non-production environments per release cycle; sandbox-vs-production routing verified on every change to the validation service.

---

## 18. Framework alignment

| Framework | Reference | Relevance |
| --- | --- | --- |
| OWASP MASVS v2 | Control groups, among them MASVS-CODE and MASVS-PRIVACY | Mobile verification standard |
| OWASP MASTG v2 | Testing profiles MAS-L1, MAS-L2, MAS-R, MAS-P | Test methodology |
| OWASP Mobile Top 10 | Threat taxonomy | Threat coverage |
| Apple Platform Security and App Store Review Guidelines | Apple | iOS platform |
| Android Enterprise security model and Play Console policy | Android | Android platform |
| NIST SP 800-163 Rev. 1 | Vetting the Security of Mobile Applications | US baseline |
| NIST SP 800-124 Rev. 2 | Guidelines for Managing the Security of Mobile Devices in the Enterprise | Endpoint cross-walk |
| ISO/IEC 27001:2022 | A.5.14, A.8.21, A.8.25 to A.8.34 | Information transfer; secure development |
| GDPR / UK GDPR / equivalents | Privacy framework | Privacy compliance |
| ATT&CK (Mobile) | MITRE | Threat coverage |

---

## 19. Limitations

This standard is a CC BY-SA 4.0 baseline. Mobile platforms and store policies change frequently; the standard expresses requirements rather than vendor-specific implementations. Adopting organizations select the MAS testing profiles per application tier and confirm current platform-store policy at each release.

---

**End of Document**
