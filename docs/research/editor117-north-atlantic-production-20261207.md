# Editor117 — North Atlantic production candidate

Base f21ace17123b9d94864e117f8b7a69fc5d909a45; dependency #875 fixed 60424302b9cfe0e13958344cdef35780721a9705. Independent branch; no merge or deploy.

LR39: McGuinness 2017 printed pp.251,253,254,255 (maps 4.1,4.3–4.5), 1684/1691/1697/1698: 3/10/2/6 recorded arrivals respectively. p221 documents fish in 1691 only. p282 ration context. TNA CO33/13 is cited by thesis; original folios not opened. 1690 map shows no Newfoundland line but missing quarter, not zero annual arrivals. No tonnage or reconstructed tracks.

LR37: Bradbeer paras17–19 and n3; institutional Pope transcriptions and name index. 1675 Delight (Bideford), 1676 Olive Branch (Bideford), 1677 Concord (Plymouth) at Ferryland. The 1677 full return has not been opened; institutional name index corroborates. Home port is not a verified voyage departure port. Exclude Mermaid due to discrepancy; retain CO1/38 (79)/(70) discrepancy. Offshore regional endpoints, not ports or actual tracks.

LR38 held outside production: Darlene Abreu-Ferreira, 'The English Mercantile Community in Seventeenth-century Porto: A Case Study of the Early Newfoundland Trade' (2003), [article](https://journals.lib.unb.ca/index.php/NFLDS/article/download/143/242?inline=1), Tables 5–6 and related text (see #868 evidence). 260 of 320 inspected English cod vessels with known origin from Newfoundland, 1657–1698; 303 total English cod consignments 1639–1682, all origins. Aggregate intervals cannot supply individual observation years. Bradbeer outbound sample destinations Portugal 5, Spain 4, Straits 5 (1698–1701/1708) are not verified arrival ports. No line enabled from aggregate.

Later British West Indies regional cod exports, Shannon Ryan, 'Fishery to Colony: A Newfoundland Watershed, 1793–1815' (1983), [Acadiensis 12(2), printed p47 Table III](https://journals.lib.unb.ca/index.php/Acadiensis/article/download/11587/12336/15581#page=14) (quintals): 1797 35008; 1803 64248; 1804 41590; 1805 81488; 1806 100936; 1807 103418; 1808 115677; 1809 133359; 1810 151869 (some districts absent); 1811 152184; 1812 91864. 1801 includes US; heading changes in 1813. Not allocated to Barbados; no map route enabled. Keep original unit.

Exact evidence: .github/qa/editor117-north-atlantic-evidence.json (b45e56d957660f31d7c030c7a741e3ba2879158b).

## Direct checks on production data commit 5737e8187479aa5baeb7d6bb6b8cfd7fe1008646 / test commit def126bf4b115baffeaee76925b3c58194a08714

- Connector readback: exact ID removal restores all 10 prior routes and 91 sources; both articles equal upstream plus the declared increments. Actual contract validation and published section verification executed in V8; actual app selector 503 years × 3 modes passed (1509).
- Local GSHHS intermediate (basemap-data 2.0.0, Shapely 2.1.2, pyproj 3.7.2): 10/10 edges 0 m land overlap, positive and water controls passed, same projected intersection method. Independent JS regional ring check against repository Natural Earth 110m topology: 10/10 edges no land intersection, controls passed. Full official dual-mask and real browser jobs remain necessary; these direct checks are not CI or browser results.
