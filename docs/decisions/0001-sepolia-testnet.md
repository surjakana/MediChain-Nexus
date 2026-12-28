# ADR-0001: Use Ethereum Sepolia (`SepoliaETH`) for Testnet Anchoring

**Date:** 2026-12-28  
**Status:** Accepted

## Context
The baseline project plan suggested Polygon Amoy as an example prototype test network while keeping the blockchain network behind `AnchorInterface`. The team has decided to use **Ethereum Sepolia (`SepoliaETH`, Chain ID `11155111`)** instead.

## Decision
Use **Ethereum Sepolia (`11155111`)** with Etherscan (`https://sepolia.etherscan.io`) as the prototype testnet behind `AnchorInterface`.

## Impact by Member
* **Member 1 (Member A):**
  * **P0–P7:** No impact on core platform, manufacturing, or quality logic.
  * **Config (`.env.example`):** Updated to `SEPOLIA_RPC_URL`, `SEPOLIA_CHAIN_ID=11155111`, `SEPOLIA_EXPLORER_BASE_URL`, and `ANCHOR_WALLET_PRIVATE_KEY` (kept empty in git).
  * **P8 (Integrity Status Page & Staging Secrets):** The Admin/Auditor Integrity Status page reads network metadata and explorer URLs from `AnchorInterface.get_status_summary(...)` (no hardcoded network name), and staging secret management holds the Sepolia RPC key and SepoliaETH wallet key.
* **Member B:** No code impact (support & review in P8).
* **Member C:** Configure Hardhat (`contracts/`) for `sepolia` (Chain ID `11155111`), deploy the anchor contract to Sepolia using `SepoliaETH`, point `web3.py` adapter to `SEPOLIA_RPC_URL`, and account for ~12s Ethereum Sepolia block times & gas in the P2/P8 cost-and-delay note.
