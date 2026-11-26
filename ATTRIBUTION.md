# ATTRIBUTION & CONTENT SOURCES

All website copy is original. Reference sites used for **ideas only — nothing scraped verbatim**:

- agri-tech-6rs5.vercel.app — role-based IA pattern inspiration
- sparky-ai-operation-dronagiri.vercel.app — ops-dashboard concept
- farmonaut.com satellite-imagery-api blog — NDVI/EVI/NDWI index definitions (facts, cited in Intelligence copy)
- cropin-clone blog / Cropin original — watershed-monitoring workflow idea
- geosat.space agriculture — VHR spec concepts (40cm / multispectral) paraphrased
- arxiv Space2Ground 2.0 (Sentinel-1/2 + Mapillary, CC-BY-4.0) — fusion-method reference; if figures reused, attribute + link DOI/Zenodo

## Media in `frontend/public/`

- `hardware/*.jpg` — real AGRI-GRID bench-built prototype nodes, PCB, wiring, enclosure and LoRa radio tests. Team's own photos (13 Jul 2026).
- `imagery/water-*.jpg`, `imagery/road-*.jpg` — team's own segmentation runs: input satellite scenes plus binary water / road-bund masks shown as the space-side preprocessing pipeline. Not certified remote-sensing products.
- `imagery/paddy-*.jpg` — stock paddy-terrain photography from Unsplash, used only as labelled reference imagery. Unsplash License (free to use, attribution appreciated): https://unsplash.com/license
- `imagery/field-*.jpg`, `imagery/rice-terraces.jpg` — additional Unsplash reference photography (Unsplash License).

Map tiles: © OpenStreetMap contributors / © Esri World Imagery (attributed in-app).

SAR + weather **values** are SIMULATED and labelled in UI. AWD methane 30–50% = IRRI literature, not measured. Battery life (6–10 months) and LoRa range (1–5 km) are design targets from the build plan, not field-measured results.

3D field representation in the product is computed live in-browser (inverse-distance-weighted water surface over the demo polygons) rather than an imported 3D asset. Expert-made 3D field models on Sketchfab / CGTrader / Meshy are licence-gated behind account logins and cannot be redistributed inside this repo, so none are bundled.
