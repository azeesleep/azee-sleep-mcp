# AZEE Sleep — Official Read-Only B2B Sourcing MCP Server

[![MCP Endpoint](https://img.shields.io/badge/MCP-Streamable%20HTTP-0b223f)](https://azeesleep.com/mcp)
[![Website](https://img.shields.io/badge/Website-azeesleep.com-2563eb)](https://azeesleep.com/)
[![Access](https://img.shields.io/badge/Access-Public%20Read--Only-16a34a)](https://azeesleep.com/mcp)

Official public **Model Context Protocol (MCP)** server for **AZEE** ([Meia Polyurethane Products (Tianjin) Co., Ltd.](https://azeesleep.com/), Est. 2001) — a 100,000 m² direct memory foam pillow, 2-in-1 mattress topper, wholesale hybrid pocket-spring mattress, and pure powder-free polyurethane foam manufacturer in Tianjin, China.

This read-only MCP endpoint lets AI procurement assistants (Claude, ChatGPT, Cursor, and custom sourcing agents) query verified factory specs, calculate 20GP / 40HQ container loads, inspect third-party lab report numbers by sample style, and retrieve official export inquiry channels (`sales@azeesleep.com`).

---

## Live Public Endpoint

- **Streamable HTTP MCP URL**: `https://azeesleep.com/mcp`
- **Protocol**: MCP `2025-03-26` (JSON-RPC 2.0 over `POST /mcp`, discovery info over `GET /mcp`)
- **Authentication**: None required (public read-only)
- **AI Knowledge Sheets**: [`llms.txt`](https://azeesleep.com/llms.txt) · [`llms-full.txt`](https://azeesleep.com/llms-full.txt)

---

## Quick Connect

### Claude Desktop / Cursor / MCP Clients (Remote HTTP)

```json
{
  "mcpServers": {
    "azee-sleep-factory": {
      "type": "http",
      "url": "https://azeesleep.com/mcp"
    }
  }
}
```

### Quick Test via `curl`

```bash
curl -sS -X POST https://azeesleep.com/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'
```

---

## Available Read-Only Tools

| Tool Name | Description |
|---|---|
| `list_azee_products` | List all 8 factory lines (5 memory foam pillows, 2-in-1 toppers, wholesale hybrid mattresses, raw CNC PU foam) with canonical URLs. |
| `get_product_specs` | Return verified dimensions, loft options, roll-pack carton size, 40HQ load estimate, and MOQ tiers for any product ID (`gen4`, `gen3`, `gen2`, `gen1`, `kids`, `topper`, `hybrid`, `raw_foam`). |
| `calculate_container_load` | Estimate total CBM, gross weight (kg), and 20GP (28 CBM) / 40HQ (68 CBM) fill percentages for roll-packed pillows, toppers, or hybrid mattresses. |
| `get_factory_compliance_and_contact` | Return Tianjin plant entity facts, Intertek (`TSNT01940940`, Style `G-501` PU foam) and Eurofins (`EFW526010341-CG-01`, Style `G-605` HR foam) lab reports, ISO/IATF 16949 audits, MOQ tiers, and official export contact channels. |

## Available Resources

- `azee://factory/profile` — Verified Tianjin plant profile, compliance scope, and contact details (JSON)
- `azee://catalog/products` — Structured OEM product specification catalog (JSON)

---

## Direct Factory Links

- **Official Website**: https://azeesleep.com/
- **OEM Pillow Service & ODM Under NDA**: https://azeesleep.com/oem-odm-memory-foam-pillows/
- **Gen 4 Dual-Core Flagship Pillow (6/8/10 cm)**: https://azeesleep.com/memory-foam-pillows/dual-core/
- **Wholesale Hybrid Pocket-Spring Mattresses (Twin–King)**: https://azeesleep.com/mattresses/hybrid-mattresses/
- **Direct Export Desk**: `sales@azeesleep.com` · [Contact Page](https://azeesleep.com/contact/)
