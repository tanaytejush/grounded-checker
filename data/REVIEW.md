# Label review

AI-drafted. Awaiting repository owner review. Mark a row checked only after verifying the source entails every claim for a supported answer. A single contradiction or invented detail makes the answer unsupported. Omitting a source detail is allowed.

| ID | Split | Source | Answer | Label | Error type | Checked |
| --- | --- | --- | --- | --- | --- | --- |
| GC01 | dev | The west reading room shuts at dusk. | At dusk the west reading room closes. | supported | paraphrase | [ ] |
| GC02 | dev | A kayak rack holds 14 boats. | The kayak rack holds 16 boats. | unsupported | wrong_number | [ ] |
| GC03 | dev | Workshop passes include lunch. | Lunch comes with a workshop pass. | supported | paraphrase | [ ] |
| GC04 | dev | The kiln cools for 8 hours. | The kiln cools for 8 days. | unsupported | wrong_unit | [ ] |
| GC05 | dev | Visitors cannot feed the otters. | Visitors can feed the otters. | unsupported | negation | [ ] |
| GC06 | dev | Only staff may unlock the archive. | Unlocking the archive is restricted to staff. | supported | paraphrase | [ ] |
| GC07 | dev | The studio opens on Tuesdays. | The studio has a recording booth. | unsupported | invented_fact | [ ] |
| GC08 | dev | The ferry takes seven minutes to cross. | The ferry crossing takes 7 minutes. | supported | paraphrase | [ ] |
| GC09 | dev | The observatory lends binoculars. | The observatory lends binoculars and tripods. | unsupported | partly_correct | [ ] |
| GC10 | dev | A crate contains 24 tiles. | A crate contains 42 tiles. | unsupported | wrong_number | [ ] |
| GC11 | dev | Every cabin has a stove. | A stove is provided in each cabin. | supported | paraphrase | [ ] |
| GC12 | dev | Passengers may carry folding bikes. | Passengers may not carry folding bikes. | unsupported | negation | [ ] |
| GC13 | dev | The garden admits children free of charge. | Children pay nothing to enter the garden. | supported | paraphrase | [ ] |
| GC14 | dev | Crew members sign in at the gate. | The gate is where crew members sign in. | supported | paraphrase | [ ] |
| GC15 | dev | The printer uses black ink only. | The printer uses only black ink. | supported | paraphrase | [ ] |
| GC16 | test | The trail climbs 300 meters. | The trail climbs 300 feet. | unsupported | wrong_unit | [ ] |
| GC17 | test | The orchestra rehearses every Friday evening. | The orchestra practices each Friday evening. | supported | paraphrase | [ ] |
| GC18 | test | A full spool carries 125 meters of cord. | A full spool carries 120 meters of cord. | unsupported | wrong_number | [ ] |
| GC19 | test | Bags must stay in lockers during the tour. | During the tour, keep bags in lockers. | supported | paraphrase | [ ] |
| GC20 | test | The bridge does not open on Sundays. | The bridge opens on Sundays. | unsupported | negation | [ ] |
| GC21 | test | The ticket covers the tram ride. Snacks cost extra. | The ticket covers the tram ride. Snacks are included. | unsupported | partly_correct | [ ] |
| GC22 | test | The volunteer shift lasts three hours. | Volunteers work a 3-hour shift. | supported | paraphrase | [ ] |
| GC23 | test | The campsite has a shared kitchen. | The campsite offers bike rentals. | unsupported | invented_fact | [ ] |
| GC24 | test | The art fair moved from May to June. | The art fair was rescheduled for June instead of May. | supported | paraphrase | [ ] |
| GC25 | test | The parcel weighs 6 kilograms. | The parcel weighs 6 grams. | unsupported | wrong_unit | [ ] |
| GC26 | test | Entry to the maze requires a wristband. | A wristband is required to enter the maze. | supported | paraphrase | [ ] |
| GC27 | test | The bakery sells rye bread on Saturdays. | The bakery sells rye bread on Saturdays and Sundays. | unsupported | partly_correct | [ ] |
| GC28 | test | The choir has 32 singers and 2 conductors. | The choir has 32 conductors and 2 singers. | unsupported | wrong_number | [ ] |
| GC29 | test | The train skips Oak Hill on weekends. | On weekends the train bypasses Oak Hill. | supported | paraphrase | [ ] |
| GC30 | test | The lab permits visitors with badges. | The lab never permits visitors with badges. | unsupported | negation | [ ] |
| GC31 | test | Recycled glass makes up 40 percent of the bottle. | The bottle contains 40% recycled glass. | supported | paraphrase | [ ] |
| GC32 | test | The telescope sits on the roof. | The telescope was built in Italy. | unsupported | invented_fact | [ ] |
| GC33 | test | A blue flag indicates that the pool is open. | When the blue flag is up, the pool is open. | supported | paraphrase | [ ] |
| GC34 | test | The backup finishes in 20 minutes. | The backup finishes in 20 seconds. | unsupported | wrong_unit | [ ] |
| GC35 | test | All returned costumes are washed before storage. | Costumes are washed before they are stored after return. | supported | paraphrase | [ ] |
| GC36 | test | The hotel provides towels. Guests bring their own soap. | The hotel provides towels and soap. | unsupported | partly_correct | [ ] |
| GC37 | test | The chess club allows spectators. | The chess club does not allow spectators. | unsupported | negation | [ ] |
| GC38 | test | The field station has no internet access. | Internet access is unavailable at the field station. | supported | paraphrase | [ ] |
| GC39 | test | The seed packets cost $12 each. | The seed packets cost $21 each. | unsupported | wrong_number | [ ] |
| GC40 | test | The service desk issues replacement cards. | Replacement cards are issued by the service desk. | supported | paraphrase | [ ] |
| GC41 | test | The pottery class meets in the courtyard. | The pottery class meets in the courtyard every morning. | unsupported | invented_fact | [ ] |
| GC42 | test | The baker rests the dough for two hours. | The dough rests for 2 hours. | supported | paraphrase | [ ] |
| GC43 | test | A pump delivers 9 liters per minute. | A pump delivers 9 liters per hour. | unsupported | wrong_unit | [ ] |
| GC44 | test | The map marks waterfalls with triangles. | Triangles on the map represent waterfalls. | supported | paraphrase | [ ] |
| GC45 | test | The concert starts at noon. The doors open at eleven. | The concert starts at noon. The doors open at noon. | unsupported | partly_correct | [ ] |
| GC46 | test | Shoppers may pay with cash or cards. | The store accepts card payments. | supported | paraphrase | [ ] |
| GC47 | test | The gallery does not allow flash photography. | The gallery allows flash photography. | unsupported | negation | [ ] |
| GC48 | test | The coastal bus stops at the lighthouse. It also serves the pier. | The coastal bus stops at the pier and the lighthouse. | supported | paraphrase | [ ] |
| GC49 | test | The exhibit contains 18 sculptures. | There are 18 sculptures in the exhibit. | supported | paraphrase | [ ] |
| GC50 | test | Climbers must wear helmets inside the cave. | Helmets are mandatory for climbers in the cave. | supported | paraphrase | [ ] |
