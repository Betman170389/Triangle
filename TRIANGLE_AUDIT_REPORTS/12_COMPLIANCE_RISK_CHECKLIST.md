# 12 — Compliance & Legal Risk Checklist (India)

> **Disclaimer:** This checklist identifies technical and product risk areas for review by qualified legal and SEBI compliance counsel. It is **not** legal advice.

| Area | Status | Risk & Required Action |
| :--- | :--- | :--- |
| **SEBI Investment Adviser / Research Analyst Regulations** | **REVIEW REQUIRED** | AI-generated buy/sell plans or recommendations offered publicly could trigger SEBI RA/IA registration requirements depending on business model & monetization. |
| **SEBI Retail Algorithmic Trading Framework** | **REVIEW REQUIRED** | Automated/API order routing to Indian brokers may require exchange/broker algo-ID tagging, static IP whitelisting, and approval. |
| **NSE / BSE Market Data Licensing** | **HIGH RISK** | Yahoo Finance is **not** licensed for commercial redistribution to paying external users. Obtain an official NSE/BSE/broker data redistribution license before commercial launch. |
| **Broker API Terms of Service** | **REVIEW REQUIRED** | Zerodha Kite, Dhan, Fyers, and Angel One restrict multi-user SaaS redistribution vs personal API usage. Verify commercial partnership agreements. |
| **DPDP Act 2023 (Privacy & Consent)** | **NOT IMPLEMENTED** | Missing privacy policy, explicit user consent flows, data-deletion endpoint, and India-region data-residency confirmation. |
| **MIT License Compliance (`HKUDS/Vibe-Trading`)** | **COMPLIANT** | Original `LICENSE` and `NOTICE` files preserved in full; upstream attributed in `README.md` and `README_UPSTREAM.md`. |
| **Risk Disclosures & Disclaimers** | **PARTIAL** | Disclaimers appear in `README.md`, `triangle_prompts.py`, `IndiaDesk.tsx`, and the public website. Add mandatory terms-of-service & risk-disclosure acceptance gate on signup. |
| **Immutable Audit Trails & Retention** | **PARTIAL** | `PaperIndiaBroker` maintains an in-memory `audit_log`; persistent, tamper-evident retention (5+ years if regulated) is **not** implemented yet. |
| **Marketing Claims vs Actual Functionality** | **CHECK** | Ensure public website clearly labels live broker adapters as *Adapter Ready (Opt-In, Sandbox Verification Pending)* and F&O margin as *estimated approximation*. |
