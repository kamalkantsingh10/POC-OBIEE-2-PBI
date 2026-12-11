# Hierarchies: the drill paths
Unit: hierarchies
Kind: hierarchies
Subject area: Population (estate sampleapp)
Facts from: logical_dimensions, logical_level_keys, logical_levels, presentation_hierarchies, presentation_level_columns, presentation_levels
Rows of this packet a document must cover: 2. Each is on a line that ends with (REQUIRED).
To cite a fact, copy the marker in square brackets that follows it, exactly as written. "->" points at another row.

## Dimensions and their levels

- Dimension "RegionDim" in business model "Population": 3 levels; marked as a time dimension: not recorded. [kb:sampleapp::bmm::Population.RegionDim] (REQUIRED)
    - Default root level: "Grand Total". [kb:sampleapp::bmm::Population.RegionDim]
    - Level 0 "Grand Total" (grand total); member count as recorded 1; key column: none recorded [kb:sampleapp::bmm::Population.RegionDim.Grand Total]
        - Level directly above it (its parent): none recorded (a top level); level(s) directly below it (its children): "State". [kb:sampleapp::bmm::Population.RegionDim.Grand Total]
    - Level 1 "State"; member count as recorded 1; key column: "Region"."State" -> sampleapp::bmm::Population.Region.State [kb:sampleapp::bmm::Population.RegionDim.State]
        - Level directly above it (its parent): "Grand Total"; level(s) directly below it (its children): "City". [kb:sampleapp::bmm::Population.RegionDim.State]
        - Key "STATE" of level "State": primary key of the level not recorded; chronological key not recorded; used for drill-down true; made of column(s) "Region"."State". [kb:sampleapp::bmm::Population.RegionDim.State.key.STATE]
        - Key "State ID" of level "State": primary key of the level true; chronological key not recorded; used for drill-down not recorded; made of column(s) "Region"."State ID". [kb:sampleapp::bmm::Population.RegionDim.State.key.State ID]
    - Level 2 "City"; member count as recorded 1; key column: "Region"."City" -> sampleapp::bmm::Population.Region.City [kb:sampleapp::bmm::Population.RegionDim.City]
        - Level directly above it (its parent): "State"; level(s) directly below it (its children): none recorded (a lowest level). [kb:sampleapp::bmm::Population.RegionDim.City]
        - Key "CITY" of level "City": primary key of the level true; chronological key not recorded; used for drill-down true; made of column(s) "Region"."City". [kb:sampleapp::bmm::Population.RegionDim.City.key.CITY]
        - Key "City ID" of level "City": primary key of the level not recorded; chronological key not recorded; used for drill-down not recorded; made of column(s) "Region"."City ID". [kb:sampleapp::bmm::Population.RegionDim.City.key.City ID]
    - Offered to report authors as hierarchy "RegionDim" in presentation table "Region"; 3 levels. [kb:sampleapp::pres::Population.Region.RegionDim] (REQUIRED)
        - Presentation level 0 "Grand Total"; logical level "Grand Total". [kb:sampleapp::pres::Population.Region.RegionDim.Grand Total]
        - Presentation level 1 "State"; logical level "State". [kb:sampleapp::pres::Population.Region.RegionDim.State]
            - Shows column "State". [kb:sampleapp::pres::Population.Region.RegionDim.State.0]
        - Presentation level 2 "City"; logical level "City". [kb:sampleapp::pres::Population.Region.RegionDim.City]
            - Shows column "City". [kb:sampleapp::pres::Population.Region.RegionDim.City.0]

