# Common Operating Picture location references

Source geometry describes what the publisher supplied. A dashed reference marker instead identifies a community, airport, country or territory, or a road corridor. Never use a reference to infer an incident site, affected service boundary or safe route. Check the publisher before acting. A record with no defensible match stays visible for review.

The collector accepts consistent GeoRSS and WGS84 alert points, single-position work zones and complete lines up to 1,024 vertices. It checks bounds and rejects conflicting positions. A Transport for London road envelope must be a closed rectangular extent in the service region. No address, title fragment, publisher office or default map center substitutes for a location.

## Public reference data

- [Natural Resources Canada, Canadian Geographical Names](https://open.canada.ca/data/dataset/e27c6eba-3c5d-4051-9db2-082dc6411c2c). Contains information licensed under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada). Match unique populated place or administrative area names in Newfoundland and Labrador to the water advisory community field. Consult the [provincial water service](https://maps.gov.nl.ca/water/mapservices.htm) for current coverage.
- [OurAirports](https://ourairports.com/data/), public domain, without warranty. Use unique US airport codes where the local and IATA codes agree. Exclude airspace control elements.
- [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public domain. Use label positions for unique travel advice names and historical statistics by territory code. France, Norway and Kosovo have explicit code mappings. A label represents a territory for display only. It does not resolve disputed boundaries.

## Reproduction and release

Keep raw downloads outside the application. Use these filenames and SHA-256 values. The source URLs can change in place. Review any replacement and its licence before updating the pinned inputs.

- [cgn.zip](https://ftp.maps.canada.ca/pub/nrcan_rncan/vector/geobase_cgn_toponyme/prov_csv_eng/cgn_nl_csv_eng.zip) `2003b1c080958f663a935e590ab00e550748cc1f126fe45ffb58c55ddb61303a`
- [airports.csv](https://ourairports.com/data/airports.csv) `ee6189b7f993f706271d5b12b9b8fd867c5676bb1d9d33b992a04985a71e909a`
- [world.json](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson) `239eec57ac17f100a11e2536cffc56752c318b50ae765b0918ff7aab4ce8f255`

Run `python tools/build_location_references.py INPUT_DIRECTORY location_references.py` and compare bytes before promotion. The runtime performs no external lookup. No member records enter this generator.

Validate the display before changing the scheduled collector. Verify each component separately after rollout. Wait for a successful collection for each source. Compare IDs, existing shapes, reference labels and remaining gaps using the same snapshot. Grouped markers may represent several records. No database rewrite is part of the change. Keep the previous images available for rollback and prevent older viewers from showing references without labels.
