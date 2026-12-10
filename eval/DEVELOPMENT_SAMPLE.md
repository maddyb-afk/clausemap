# Development sample prepared for lawyer review

These 18 cases are machine-selected drafts, one per baseline clause category.
They are not frozen, lawyer-validated, or benchmark results. The reviewer must confirm
the source passage, matter context, provenance cluster and abstention expectation.

| Category | Query document | Agreement type | Source kind | Section/span |
| --- | --- | --- | --- | --- |
| `parties` | Software License Agreement (`cm-2fd1f3ff127900c0`) | `technology_license` | `sec_edgar` | MASTER FULFILLMENT SYSTEM ACQUISITION & SOFTWARE LICENSE AGREEMENT / `span-118726a480a4c6aeb44b` |
| `term` | Supply Agreement (`cm-3c36cf27b90a246c`) | `supply_manufacturing` | `sec_edgar` | 12. \| TERM / `span-13e49912647c8bda35e0` |
| `renewal` | Self-Serve Subscription Agreement (`cm-176b2e1b6fe21490`) | `online_service_terms` | `canonical_web` | 2.4 Subscription Terms, Renewals, and Cancellations / `span-426ab7c11ed0a35fa9f8` |
| `termination` | Reseller Agreement (`cm-61571f96ba7dcfc6`) | `preliminary_agreement` | `sec_edgar` | 14.3 \| Effect of Termination. / `span-fd1930c6e3b2389ce15c` |
| `fees_payment` | Software License Agreement (`cm-d6f465a454222ee9`) | `technology_license` | `sec_edgar` | 4. \| Fees and Payment. / `span-72ead8cdc91c4227a3dc` |
| `warranties` | AGREEMENT AND PLAN OF MERGER BY AND AMONG QUANTUM COMPUTING INC., PROJECT ALPHA (`cm-c373f09db18a03bf`) | `corporate_transaction` | `sec_edgar` | 5. REPRESENTATIONS, WARRANTIES AND CERTAIN AGREEMENTS OF INVESTOR . The Investor hereby represents and warrants to, and / `span-f4c3814d7f73429c6ebe` |
| `disclaimers` | SOFTWARE LICENSE AGREEMENT DATED AS OF DECEMBER 6, 2024, BETWEEN LEDDARTECH HOLD (`cm-c3003f7e3906c5ee`) | `technology_license` | `sec_edgar` | 5.4. \| Warranty Disclaimer . Except as expressly provided herein, no warranty is provided hereunder. / `span-c552ad8793c8135823cf` |
| `limitation_of_liability` | RESELLER AGREEMENT, DATED AS OF JULY 31, 2019 (`cm-ce43096d99d43acf`) | `sales_distribution` | `sec_edgar` | 10. Limitation of Liability / `span-e2af5775b615b9195ef4` |
| `indemnification` | SOFTWARE LICENSE AGREEMENT, DATED JANUARY 4, 2021, BY AND BETWEEN CUSTOMERS BANK (`cm-319b2e9f39a9f783`) | `technology_license` | `sec_edgar` | 6. Indemnification; / `span-aca89aefaed558f0ea16` |
| `ip_ownership` | AGREEMENT AND PLAN OF MERGER (`cm-73c4b813f8e1558a`) | `corporate_transaction` | `sec_edgar` | 3.19 Intellectual Property . / `span-98a66a052b987b489856` |
| `licenses` | Software License Agreement (`cm-ac4caa767f0aa052`) | `technology_license` | `sec_edgar` | 1. LICENSE GRANTED / `span-1c57731d7400a43df4e9` |
| `confidentiality` | Technology License Agreement (`cm-5484c64ac7c22f6a`) | `technology_license` | `sec_edgar` | 8.3 \| Confidentiality of Terms of Agreement / `span-8d6290b181ec3619ee00` |
| `data_privacy` | AGREEMENT AND PLAN OF MERGER, DATED AS OF DECEMBER 30, 2023, BY AND AMONG CLIMAT (`cm-18951b2311363946`) | `corporate_transaction` | `sec_edgar` | 3.26 Privacy; Data Security . / `span-a630300949dc97a8f90e` |
| `assignment` | LICENSE, DEVELOPMENT AND COMMERCIALIZATION AGREEMENT BETWEEN THE REGISTRANT (AS (`cm-aab5bfbfde57f36f`) | `commercialization` | `sec_edgar` | 21 Non-assignability / `span-50d632d68c58096763a2` |
| `governing_law` | Supply Agreement (`cm-3c36cf27b90a246c`) | `supply_manufacturing` | `sec_edgar` | 30. \| CHOICE OF LAW AND JURISDICTION / `span-46b39c2e3bd52ba3dcd9` |
| `dispute_resolution` | Reseller Agreement (`cm-61571f96ba7dcfc6`) | `preliminary_agreement` | `sec_edgar` | 16.1 \| Dispute Resolution. / `span-d9c2deac453cc2f83b00` |
| `force_majeure` | LICENSE, DEVELOPMENT AND COMMERCIALIZATION AGREEMENT BETWEEN AIT THERAPEUTICS, INC (`cm-1864b1d5c477051d`) | `commercialization` | `sec_edgar` | 19. Force Majeure . / `span-791b5b5dcbcd04cb8fbb` |
| `modification_amendment` | Reseller Agreement (`cm-9bf854ea2e0c978d`) | `services` | `sec_edgar` | 31.1 Amendments. This Agreement may not be amended or modified except by written instrument signed by the Parties. / `span-0c1920722a16df59db1f` |

## What the reviewer does next

Follow `docs/LAWYER_VALIDATION_GUIDE.md`. Reject or replace weak cases; fill in the
represented role, negotiating position and fallback; verify cluster independence;
then set `case_review_status` to `lawyer_confirmed_frozen` and record `frozen_at`.
Do not calculate or publish performance from these machine drafts.
