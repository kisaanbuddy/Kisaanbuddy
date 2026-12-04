# Digital Mandi: data-source and photographic provenance

Checked 3 December 2026 (Asia/Calcutta). These are bounded source and access checks, not certification of all records held by the deployed service.

## AGMARKNET through Government Open Data

The authoritative [OGD Swagger document](https://www.data.gov.in/backend/dataapi/v1/swagger/9ef84268-d588-465a-a308-a864a43d0070) identifies **Current Daily Price of Various Commodities from Various Markets (Mandi)** and the HTTPS endpoint `api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070`.

The checked contract requires an `api-key` and an output `format` of JSON, XML or CSV. It documents offset pagination, a limit up to 1,000, and filters for state (`state.keyword`), district, market, commodity, variety and grade. The documented public demonstration key is capped at ten records; production should use an account-provisioned key stored only in backend configuration. The key itself is not copied into this repository or frontend.

The specification was retrieved successfully. A one-record JSON request with that public demonstration credential returned **HTTP 429**. No price payload or current reporting date was validated, and no data from the probe was imported. The sanitized result is in [mandi-ogd-probe.json](mandi-ogd-probe.json). This establishes the documented access contract, not current end-to-end feed availability. A configured deployment must validate an actual authorized response before reporting successful synchronization.

The specification names the Government Open Data License—India. [The official license page](https://data.gov.in/Godl) describes permitted use and attribution requirements; its rendered shell was inconsistent during inspection. The [official NIC OGD brochure](https://www.nic.in/wp-content/uploads/2023/04/OGD.pdf) independently identifies GODL and commercial/noncommercial reuse. Source and license attribution must accompany reused data; an official source label must not imply endorsement of KisaanBuddy or guaranteed merchant sale terms.

The existing integration expects fields such as state, district, market, commodity, variety, arrival date and min/max/modal price. The Swagger response description does **not** enumerate a complete row schema. Validate those fields, reporting dates and numerical ordering in the importer instead of assuming any JSON response is usable market evidence. Retain observation date separately from retrieval time, canonical currency/unit, original source, and import provenance. A newly fetched older observation is still historical data.

## e-NAM and state/APMC boards

The [official e-NAM trade dashboard](https://enam.gov.in/web/dashboard/trade-data) was accessible as a public page. That is not evidence of a documented, authorized redistribution API. No e-NAM private API, credential, transaction service or scraping integration was added on the strength of the page. Its [official mobile guide](https://enam.gov.in/web/docs/eNAMMobileApp.pdf) describes price lookup, but does not substitute for an application data-access agreement.

No state-board/APMC production endpoint, licensing agreement, verified address directory or coordinate dataset was established by this check. A government link or market-name string alone must not be converted into a verified map pin, contact number, road distance or trading schedule. Additional sources can be integrated once their access terms, data schema, provenance and update behavior are documented and tested.

## Crop photographs

The new `frontend-next/src/lib/mandi-catalog.ts` contains seven categories and thirteen crop records, with ten requested popular crops. It contains no prices, default market offers, MSP values or stock counts. The categories use an explicitly named representative crop, not a claim that its photo depicts every member of that category. Unknown commodities return no crop image rather than inheriting an unrelated photograph.

Eleven additional photographs were downloaded from Wikimedia Commons after consulting source descriptions and licensing metadata. They are resized local WebPs totaling approximately 506 KB; original subject content was not generated or replaced. A visual contact-sheet check confirmed maize cobs, potato, onion, tomato, mustard seeds, soybean plants, mature cotton, flowering sugarcane, chickpeas, banana and turmeric. Wheat and paddy reuse existing local images, also visually inspected. All photography is illustrative of the named crop and must not be represented as the exact photographed market lot or variety.

Creator, source URL, license URL and modification notices are carried by the catalogue and [the photographic provenance register](mandi-image-provenance.json). Render credits/source/license links in the interface. In particular, the maize photographer requests attribution to **Tomas Castelazo, www.tomascastelazo.com / Wikimedia Commons**. Share-alike photographs retain their applicable Creative Commons licenses after resizing; this does not license unrelated application code under those terms.

The old general image registry misattributed the reused wheat and paddy files. Their entries were corrected against the original Commons records: [wheat](https://commons.wikimedia.org/wiki/File:Wheat_field_in_Phagwara_Punjab_India.jpg) is Sixtybolts, CC BY-SA 2.0; [paddy](https://commons.wikimedia.org/wiki/File:Paddy_fields_in_India.jpg) is mtkopone/Mikko Koponen, CC BY 2.0. The correction does not certify the rest of the older image registry.

## Operational boundaries

Actual authenticated feed access, production scheduling, external notification providers and provider quotas require deployment configuration. Network failures must retain honest empty/stale states. Weather, consumer prices, model predictions and hardcoded benchmarks must not be used to manufacture missing wholesale observations. Market comparison estimates must identify farmer-entered assumptions and compare compatible commodity, variety, currency and units.
