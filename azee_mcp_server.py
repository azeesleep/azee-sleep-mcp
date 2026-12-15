#!/usr/bin/env python3
"""
AZEE Sleep — Public Read-Only MCP (Model Context Protocol) Server
Protocol: MCP Streamable HTTP (JSON-RPC 2.0 over POST /mcp)
Manufacturer: Meia Polyurethane Products (Tianjin) Co., Ltd. (Est. 2001)
Canonical Website: https://azeesleep.com/
Zero external dependencies (Python 3 standard library only).
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import sys

PROTOCOL_VERSION = "2025-03-26"
SERVER_INFO = {
    "name": "azee-sleep-factory-mcp",
    "version": "1.0.0",
}

FACTORY_PROFILE = {
    "brand": "AZEE",
    "legal_manufacturer": "Meia Polyurethane Products (Tianjin) Co., Ltd.",
    "founded": 2001,
    "facility_address": "No. 32 Baozhong Rd, Tianbao Industrial Park, Baodi District, Tianjin, China",
    "campus_area_sqm": 100000,
    "core_machinery": [
        "Norwegian Laader Berg Maxfoam continuous foaming lines",
        "Italian FEMA GIOTTO EVO horizontal digital CNC contour cutters",
    ],
    "foam_standard": "100% pure powder-free polyurethane viscoelastic & high-resilience foam (0% calcium carbonate stone-powder fillers)",
    "roll_pack_recovery": "<5% permanent height set after simulated 180-day vacuum roll-compression",
    "moq_tiers": {
        "stock_evaluation_sample": "From 1 piece (1-3 business days dispatch for current factory models)",
        "private_label_oem": "Quoted by cover fabric, label, and retail box print specification (3-5 business days custom sample post-spec; 15-25 days bulk)",
        "custom_odm_tooling": "Quoted by project under signed mutual NDA (custom CAD contours, density/ILD, proprietary molds)",
    },
    "lab_reports_by_sample_style": [
        {
            "lab": "Intertek",
            "report_number": "TSNT01940940",
            "tested_sample_style": "Style G-501 polyurethane foam",
            "standard": "California TB 117-2013 Section 3 (smolder flammability)",
            "result": "PASS (1.0-1.1 in vertical char, zero smoldering, zero open flaming)",
            "scope_note": "Applies to tested Style G-501 PU foam; custom finished-product tests (e.g. 16 CFR 1633) available per buyer program.",
        },
        {
            "lab": "Eurofins CNAS/CMA",
            "report_number": "EFW526010341-CG-01",
            "tested_sample_style": "Style G-605 white high-resilience polyurethane foam",
            "standard": "Formaldehyde extraction",
            "result": "Not Detected (<20 mg/kg MDL) — PASS",
            "scope_note": "Applies to tested Style G-605 white HR PU foam.",
        },
    ],
    "management_certifications": [
        "ISO 9001:2015",
        "IATF 16949:2016",
        "ISO 14001:2015",
        "Tianjin Municipal Green Factory",
    ],
    "contact": {
        "official_email": "sales@azeesleep.com",
        "whatsapp": "+86 15711060993",
        "whatsapp_url": "https://wa.me/message/3BJ6LHQG5N7UC1",
        "contact_page": "https://azeesleep.com/contact/",
        "oem_service_page": "https://azeesleep.com/oem-odm-memory-foam-pillows/",
        "quality_page": "https://azeesleep.com/quality-certifications/",
        "catalog_pdf": "https://azeesleep.com/assets/AZEE-2026-B2B-OEM-Catalog.pdf",
        "reply_sla": "Within 1 business day from Tianjin direct export desk",
        "video_factory_audit": "Live video factory tour available upon request",
    },
}

PRODUCTS = {
    "gen4": {
        "id": "gen4",
        "category": "pillows",
        "name": "Gen 4 Dual-Core Flagship Memory Foam Pillow",
        "url": "https://azeesleep.com/memory-foam-pillows/dual-core/",
        "dimensions_cm": "70/72 x 42 cm",
        "lofts_cm": [6, 8, 10],
        "core_construction": "Hidden blue slow-rebound viscoelastic top + ivory S-curve support base (CNC-sliced)",
        "cover": "Class-A reversible cover (A-side 95% cotton/5% spandex, B-side 88% cooling nylon/12% spandex)",
        "carton_cm": "43 x 18 x 18 cm (vacuum roll-packed FBA box)",
        "unit_cbm": 0.013932,
        "gross_weight_kg": 1.46,
        "est_40hq_pcs": "4,400-4,600 pcs",
        "launch_sample_price_usd": "27.80 (8 cm stock evaluation sample; shipping quoted separately)",
    },
    "gen3": {
        "id": "gen3",
        "category": "pillows",
        "name": "Gen 3 Dual-Height Contour Memory Foam Pillow",
        "url": "https://azeesleep.com/memory-foam-pillows/contour/",
        "dimensions_cm": "72 x 42 x 8.5/10 cm (B-wave)",
        "lofts_cm": [8.5, 10],
        "core_construction": "White CNC 6-groove cervical top + mint-blue cooling gel base",
        "cover": "Slate-navy / silver-gray tailored knit cover",
        "carton_cm": "43 x 18 x 18 cm (vacuum roll-packed FBA box)",
        "unit_cbm": 0.013932,
        "gross_weight_kg": 1.86,
        "est_40hq_pcs": "4,300-4,500 pcs",
    },
    "gen2": {
        "id": "gen2",
        "category": "pillows",
        "name": "Gen 2 Tri-Layer Deep-Sleep Memory Foam Pillow",
        "url": "https://azeesleep.com/memory-foam-pillows/tri-layer/",
        "dimensions_cm": "70 x 42 x 10 cm",
        "lofts_cm": [10],
        "core_construction": "3-in-1 core: steel-blue slow-rebound top + sand-beige fast-rebound S-wave middle + cream-ivory base",
        "cover": "100% polyester inner liner + customizable outer cover",
        "carton_cm": "43 x 18 x 18 cm",
        "unit_cbm": 0.013932,
        "gross_weight_kg": 1.55,
        "est_40hq_pcs": "4,400-4,600 pcs",
    },
    "gen1": {
        "id": "gen1",
        "category": "pillows",
        "name": "Gen 1 Classic Slow-Rebound Memory Foam Pillow",
        "url": "https://azeesleep.com/memory-foam-pillows/slow-rebound/",
        "dimensions_cm": "72 x 42 x 10 cm",
        "lofts_cm": [10],
        "core_construction": "100% pure powder-free single-core viscoelastic memory foam",
        "cover": "Cosmic Slate Gray (88% cooling nylon/12% spandex) or Classic White",
        "carton_cm": "43 x 18 x 18 cm",
        "unit_cbm": 0.013932,
        "gross_weight_kg": 1.46,
        "est_40hq_pcs": "4,400-4,600 pcs",
    },
    "kids": {
        "id": "kids",
        "category": "pillows",
        "name": "Kids Safe-Sleep Low-Loft Memory Foam Pillow",
        "url": "https://azeesleep.com/memory-foam-pillows/kids/",
        "dimensions_cm": "58 x 35 x 5 cm (pediatric low loft, ages 3-12)",
        "lofts_cm": [5],
        "core_construction": "100% pure powder-free calibrated 5 cm memory foam",
        "cover": "Class-A 95% cotton / 88% cooling nylon reversible cover with recessed concealed zipper",
        "carton_cm": "Compact FBA roll-pack box (CPSIA tracking label ready)",
        "unit_cbm": 0.0095,
        "gross_weight_kg": 0.85,
        "est_40hq_pcs": "6,000+ pcs",
    },
    "topper": {
        "id": "topper",
        "category": "mattresses",
        "name": "2-in-1 Pressure-Relief Memory Foam Mattress Topper",
        "url": "https://azeesleep.com/mattresses/memory-foam-topper/",
        "dimensions_cm": "5 cm (2+3 cm unbordered) & 8 cm (2+6 cm charcoal gusset) · 90 / 150 / 180 cm or custom US Twin–King",
        "core_construction": "2 cm pure viscoelastic memory foam top + 3/6 cm symmetric 3-zone perforated support base",
        "cover": "L-zip washable diamond-knit cover with silicone-dot anti-slip underside",
        "carton_cm": "50 x 31 x 31 cm (5 cm, 4.1-8.7 kg) & 57 x 33 x 33 cm (8 cm, 12-14 kg)",
        "unit_cbm": 0.055,
        "gross_weight_kg": 8.5,
        "est_40hq_pcs": "1,050-1,350 pcs (varies by width & 5/8 cm thickness)",
    },
    "hybrid": {
        "id": "hybrid",
        "category": "mattresses",
        "name": "Wholesale Hybrid Pocket-Spring & Memory Foam Mattresses",
        "url": "https://azeesleep.com/mattresses/hybrid-mattresses/",
        "dimensions_cm": "US Twin (38x75 in), US Full/Double (54x75 in), UK Double (135x190 cm), US Queen (60x80 in), US/UK King · 20-30 cm profiles",
        "core_construction": "3 OEM platforms pairing individually wrapped pocket springs with 100% pure powder-free memory foam comfort layers",
        "cover": "Breathable diamond-quilted euro-top knit; fiberglass-free FR barrier sock available for 16 CFR 1633 programs",
        "carton_cm": "Box-in-a-box vacuum roll-pack export carton (~0.26-0.32 CBM for Queen)",
        "unit_cbm": 0.28,
        "gross_weight_kg": 32.0,
        "est_40hq_pcs": "210-255 Queen units (40HQ mixed container with pillows supported)",
    },
    "raw_foam": {
        "id": "raw_foam",
        "category": "foam",
        "name": "Raw & CNC-Cut Pure Powder-Free Polyurethane Foam Supply",
        "url": "https://azeesleep.com/foam-materials/",
        "dimensions_cm": "Continuous foam buns, sliced sheets, rolls, and FEMA GIOTTO EVO digital CNC contour parts",
        "core_construction": "100% pure powder-free viscoelastic memory foam & high-resilience (HR) polyurethane foam under ISO 9001 & IATF 16949",
        "cover": "Unfinished raw foam or paired with OEM sewing",
        "carton_cm": "Compressed rolls, palletized blocks, or custom export cartons",
        "unit_cbm": None,
        "gross_weight_kg": None,
        "est_40hq_pcs": "Quoted by density (kg/m3), dimensions, and compression ratio",
    },
}

TOOLS = [
    {
        "name": "list_azee_products",
        "description": "List AZEE's direct-factory memory foam pillows, 2-in-1 toppers, wholesale hybrid pocket-spring mattresses, and raw CNC polyurethane foam lines with canonical URLs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["all", "pillows", "mattresses", "foam"],
                    "description": "Filter by product category (defaults to 'all').",
                }
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "get_product_specs",
        "description": "Get verified factory specifications, dimensions, roll-pack box size, 40HQ load estimate, and MOQ terms for a specific AZEE product model.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {
                    "type": "string",
                    "enum": list(PRODUCTS.keys()),
                    "description": "AZEE product identifier: gen4, gen3, gen2, gen1, kids, topper, hybrid, or raw_foam.",
                }
            },
            "required": ["product_id"],
            "additionalProperties": False,
        },
    },
    {
        "name": "calculate_container_load",
        "description": "Estimate total CBM, gross weight (kg), and 20GP (28 CBM) / 40HQ (68 CBM) container fill percentage for AZEE roll-packed pillows, toppers, or hybrid mattresses.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "product_id": {
                    "type": "string",
                    "enum": ["gen4", "gen3", "gen2", "gen1", "kids", "topper", "hybrid"],
                    "description": "Product model to calculate.",
                },
                "quantity": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100000,
                    "description": "Number of units.",
                },
            },
            "required": ["product_id", "quantity"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_factory_compliance_and_contact",
        "description": "Get verified Tianjin factory entity facts, Intertek CA TB 117-2013 (Style G-501) and Eurofins Formaldehyde-ND (Style G-605) lab report numbers, MOQ tiers, and official export contact channels (sales@azeesleep.com / WhatsApp).",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
]

RESOURCES = [
    {
        "uri": "azee://factory/profile",
        "name": "AZEE Verified Factory Profile & Compliance",
        "description": "Official entity, lab report numbers by sample style, MOQ tiers, and export contact details for Meia Polyurethane Products (Tianjin) Co., Ltd.",
        "mimeType": "application/json",
    },
    {
        "uri": "azee://catalog/products",
        "name": "AZEE Complete OEM Product Specifications",
        "description": "Structured specifications for all 5 memory foam pillows, 2-in-1 toppers, wholesale hybrid mattresses, and raw CNC foam.",
        "mimeType": "application/json",
    },
]


def call_tool(name, arguments):
    args = arguments or {}
    if name == "list_azee_products":
        cat = args.get("category", "all")
        items = [
            {
                "product_id": p["id"],
                "category": p["category"],
                "name": p["name"],
                "dimensions_cm": p["dimensions_cm"],
                "est_40hq_pcs": p["est_40hq_pcs"],
                "url": p["url"],
            }
            for p in PRODUCTS.values()
            if cat == "all" or p["category"] == cat
        ]
        return {
            "manufacturer": FACTORY_PROFILE["legal_manufacturer"],
            "category": cat,
            "count": len(items),
            "products": items,
            "inquiry_email": FACTORY_PROFILE["contact"]["official_email"],
            "oem_service_url": FACTORY_PROFILE["contact"]["oem_service_page"],
        }

    if name == "get_product_specs":
        pid = args.get("product_id")
        if pid not in PRODUCTS:
            raise ValueError(f"Unknown product_id: {pid}. Valid values: {', '.join(PRODUCTS.keys())}")
        return {
            "product": PRODUCTS[pid],
            "moq_tiers": FACTORY_PROFILE["moq_tiers"],
            "contact": FACTORY_PROFILE["contact"],
        }

    if name == "calculate_container_load":
        pid = args.get("product_id")
        qty = args.get("quantity")
        if pid not in PRODUCTS or PRODUCTS[pid]["unit_cbm"] is None:
            raise ValueError(f"Container math not supported for product_id: {pid}")
        if not isinstance(qty, int) or qty < 1:
            raise ValueError("quantity must be a positive integer")
        prod = PRODUCTS[pid]
        total_cbm = round(qty * prod["unit_cbm"], 2)
        total_kg = round(qty * prod["gross_weight_kg"], 1)
        fill_20gp = round((total_cbm / 28.0) * 100.0, 1)
        fill_40hq = round((total_cbm / 68.0) * 100.0, 1)
        return {
            "product_id": pid,
            "product_name": prod["name"],
            "quantity": qty,
            "reference_carton": prod["carton_cm"],
            "estimated_total_cbm": total_cbm,
            "estimated_gross_weight_kg": total_kg,
            "fill_20gp_percent": fill_20gp,
            "fill_40hq_percent": fill_40hq,
            "note": "Reference factory planning estimate. Confirm exact mixed-SKU loading with sales@azeesleep.com.",
            "calculator_url": "https://azeesleep.com/packaging-shipping/",
        }

    if name == "get_factory_compliance_and_contact":
        return FACTORY_PROFILE

    raise ValueError(f"Unknown tool: {name}")


def read_resource(uri):
    if uri == "azee://factory/profile":
        return json.dumps(FACTORY_PROFILE, ensure_ascii=False, indent=2)
    if uri == "azee://catalog/products":
        return json.dumps(PRODUCTS, ensure_ascii=False, indent=2)
    raise ValueError(f"Unknown resource URI: {uri}")


def handle_jsonrpc(req):
    if not isinstance(req, dict) or req.get("jsonrpc") != "2.0":
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}

    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    # Notifications have no id and require no response body
    if method.startswith("notifications/"):
        return None

    try:
        if method == "initialize":
            result = {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {
                    "tools": {"listChanged": False},
                    "resources": {"subscribe": False, "listChanged": False},
                },
                "serverInfo": SERVER_INFO,
                "instructions": (
                    "Read-only official MCP endpoint for AZEE (Meia Polyurethane Products Tianjin Co., Ltd., Est. 2001). "
                    "Use these tools to inspect verified memory foam pillow, topper, hybrid mattress, and raw CNC foam specifications, "
                    "estimate 20GP/40HQ container loads, and retrieve official export contact details (sales@azeesleep.com)."
                ),
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments") or {}
            payload = call_tool(tool_name, tool_args)
            result = {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(payload, ensure_ascii=False, indent=2),
                    }
                ],
                "isError": False,
            }
        elif method == "resources/list":
            result = {"resources": RESOURCES}
        elif method == "resources/read":
            uri = params.get("uri", "")
            text = read_resource(uri)
            result = {
                "contents": [
                    {
                        "uri": uri,
                        "mimeType": "application/json",
                        "text": text,
                    }
                ]
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}
    except ValueError as err:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32602, "message": str(err)},
        }
    except Exception as err:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32603, "message": f"Internal error: {err}"},
        }


class MCPHandler(BaseHTTPRequestHandler):
    server_version = "AZEE-MCP/1.0"

    def _send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept, MCP-Protocol-Version, Mcp-Session-Id")

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self._send_cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/mcp", "/mcp/", "/health"):
            self._send_json(
                200,
                {
                    "status": "ok",
                    "name": SERVER_INFO["name"],
                    "version": SERVER_INFO["version"],
                    "protocol": "Model Context Protocol (Streamable HTTP / JSON-RPC 2.0)",
                    "protocolVersion": PROTOCOL_VERSION,
                    "access": "public-read-only",
                    "endpoint": "https://azeesleep.com/mcp",
                    "website": "https://azeesleep.com/",
                    "llms_txt": "https://azeesleep.com/llms.txt",
                    "tools": [t["name"] for t in TOOLS],
                    "contact_email": FACTORY_PROFILE["contact"]["official_email"],
                },
            )
            return
        self._send_json(404, {"error": "Not found. Use POST /mcp for JSON-RPC 2.0 MCP calls."})

    def do_POST(self):
        path = self.path.split("?")[0]
        if path not in ("/mcp", "/mcp/"):
            self._send_json(404, {"error": "Not found. Use POST /mcp."})
            return

        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0 or length > 262144:
            self._send_json(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Invalid Content-Length"}})
            return

        raw = self.rfile.read(length)
        try:
            req = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send_json(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            return

        if isinstance(req, list):
            responses = [r for r in (handle_jsonrpc(item) for item in req) if r is not None]
            if not responses:
                self.send_response(202)
                self._send_cors()
                self.end_headers()
                return
            self._send_json(200, responses)
            return

        resp = handle_jsonrpc(req)
        if resp is None:
            self.send_response(202)
            self._send_cors()
            self.end_headers()
            return
        self._send_json(200, resp)

    def log_message(self, fmt, *args):
        sys.stdout.write(f"[azee-mcp] {self.address_string()} - {fmt % args}\n")
        sys.stdout.flush()


def main():
    host = os.environ.get("AZEE_MCP_HOST", "127.0.0.1")
    port = int(os.environ.get("AZEE_MCP_PORT", "8787"))
    httpd = ThreadingHTTPServer((host, port), MCPHandler)
    print(f"AZEE Read-Only MCP Server listening on http://{host}:{port}/mcp", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
