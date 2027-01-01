# Search filters

These fields apply when `findAdsBy` is `filters` (the default). `regions` and `towns` also apply to dealer search. Leave a field out to not filter on it. A minimum above its maximum ends the run.

## Ranges and switches

- Price in EUR: `priceMin`, `priceMax`; `pricedOnly` (true keeps ads with a price)
- Model year: `modelYearMin`, `modelYearMax`
- Size in meters: `lengthMin`, `lengthMax`, `beamMin`, `beamMax` (width), `draftMin`, `draftMax`
- Weight in kg: `weightMin`, `weightMax`
- Sleeping places: `berthsMin`, `berthsMax`
- Engine: `enginePowerMin`, `enginePowerMax` (hp), `engineHoursMin`, `engineHoursMax`, `engineYearMin`, `engineYearMax`; `withoutEngine` (true finds boats advertised without one)
- Recency: `updatedWithinDays` (1 or more)

## Free text, spelled as Nettivene spells it

- `makes`: boat makes, such as `Bella`, `Buster`, `Yamarin`; `Muu merkki` is other makes, `Omavalmiste` is self-built
- `models`: boat model names
- `towns`: Finnish town names
- `countries`: Finnish names of countries outside Finland, such as `Viro` (Estonia), `Ruotsi` (Sweden), `Espanja` (Spain)

## Fixed values

Use the value before the parenthesis.

- `boatTypes`: `Asuntoalus` (Houseboat), `Hydrokopteri` (Hydrocopter), `Ilmatyynyalus` (Hovercraft), `Jolla` (Dinghy), `Jääpursi` (Ice yacht), `Kajakki` (Kayak), `Kalastusvene` (Fishing boat), `Kanootti` (Canoe), `Kantosiipialus` (Hydrofoil), `Katamaraani` (Catamaran), `Kumivene` (Inflatable boat), `Moottori` (Boat engine), `Moottoripursi` (Motor yacht), `Moottorivene` (Motor boat), `Polkuvene` (Pedal boat), `Purjevene` (Sailboat), `Rib-vene` (RIB boat), `Saunalautta` (Sauna raft), `Soutuvene` (Rowing boat), `Surffilauta` (Surfboard), `Trimaraani` (Trimaran), `Troolari` (Trawler), `Työvene` (Work boat), `Vesijetti` (Jet ski)
- `saleStatus`: `forSale` (For sale), `sold` (Sold)
- `sellerType`: `any` (Dealers and private sellers), `dealer` (Dealer), `private` (Private seller)
- `hullMaterials`: `Alumiini` (Aluminium), `Betoni` (Concrete), `Hiilikuitu` (Carbon fiber), `Lujitemuovi` (Fiberglass), `Muovi` (Plastic), `Puu` (Wood), `Teräs` (Steel)
- `boatStyles`: `BowRider`, `Cabin`, `Day Cruiser`, `Kevytvene` (Light boat), `Kilpavene` (Racing boat), `Matka-/kilpavene` (Cruiser or racer), `Matkavene` (Cruiser), `Muu vene` (Other boat), `Open/Console`, `Pulpettivene` (Console boat), `Purjetroolari` (Sail trawler), `Puuvene` (Wooden boat), `Soutu-moottoriveneet` (Rowing and motor boats), `Soutuveneet` (Rowing boats), `Tuulilasivene` (Windshield boat)
- `equipment`: `Autopilotti` (Autopilot), `GPS`, `Jääkaappi` (Fridge), `Kaiku` (Echo sounder), `Kaiteet` (Railings), `Karttaplotteri` (Chart plotter), `Katsastettu` (Inspected), `Kaukohallintalaite` (Remote control), `Keitin` (Stove), `Keulapotkuri` (Bow thruster), `Kompassi` (Compass), `Kulkuvalot` (Navigation lights), `Kuomu` (Canopy), `Loki` (Speed log), `Maasähkö` (Shore power), `Patjat` (Mattresses), `Pelastuslautta` (Life raft), `Pelastusliivit` (Life jackets), `Sauna`, `Stereot` (Stereo), `Suihku` (Shower), `Traileri` (Trailer), `Tutka` (Radar), `Tyynyt` (Cushions), `Uimaportaat` (Swim ladder), `Uisteluvarustus` (Trolling gear), `VHF` (VHF radio), `WC` (Toilet)
- `engineMakes`: `Abini`, `Albin`, `Andros`, `Archimedes`, `Baikal`, `Bedford`, `Bernard`, `Beta Marine`, `BLMC`, `BMC`, `BMW`, `Briggs-Stratton`, `Bukh`, `Cat`, `Caterpillar`, `Chrysler`, `Crescent`, `Cummins`, `Dals Marin`, `Deutz`, `Diemmax`, `Dynamo`, `EPropulsion`, `Evinrude`, `Farymann`, `Fnm`, `Force`, `Ford`, `FordsonMajor`, `FPT Industrial S.p.a.`, `Gale`, `GM`, `Gori`, `Grady white`, `Grenaa`, `Göta Motorer`, `Hamilton Jet`, `Hangai`, `Haswing`, `Hidea`, `Hirt`, `Homelite`, `Honda`, `Honda Marine`, `Husqvarna`, `Hydra`, `Hydro`, `Hyundai`, `Ilmor`, `ILO`, `Indmar`, `Indra`, `Isuzu`, `Iveco`, `John Deere`, `Johnson`, `Karvin`, `Kawasaki`, `KIA`, `Kubota`, `Kupota`, `Lehman`, `Leyland Thornycroft`, `Lombardini`, `Man`, `Marine Propeller`, `Mariner`, `McCulloch`, `Mercedes-Benz`, `MerCruiser`, `Mercury`, `Minn Kota`, `Mitsubishi`, `Momentum`, `Monark`, `Monsoon`, `MotorGuide`, `MTU`, `Muu merkki` (Other make), `Nanni`, `Nimo`, `Nissan`, `Olympia`, `OMC`, `Pakri`, `Parsun`, `Patriot`, `PCM`, `Peninsular`, `Perkins`, `Perm`, `Piaggio`, `Poseidon`, `Rhino`, `RollsRoyce`, `Rotax`, `Sabb`, `Scania`, `Seagull`, `SeaKing`, `Seatek`, `Selva`, `Shakespeare Sigma`, `Sole Diesel`, `Solé`, `Steyr`, `Subaru`, `Suzuki`, `Tarmo`, `Terhi`, `Thruster`, `Tohatsu`, `Tomos`, `Torqeedo`, `Toyota`, `UMS`, `Valmet`, `Vanguard`, `Vaz`, `Veega`, `Vetus`, `Vire`, `VM-diesel`, `Volvo`, `Volvo Penta`, `Vortex`, `VW`, `Westerbeke`, `Wickström`, `Yamabisi`, `Yamaha`, `Yamarin`, `Yanmar`
- `engineTypes`: `Perämoottori` (Outboard), `Sisämoottori` (Inboard), `Sisäperämoottori` (Stern drive), `Sähkömoottori` (Electric motor), `Vesiturbiini` (Water jet)
- `fuelTypes`: `Bensiini` (Petrol), `Diesel`, `Kaasu` (Gas), `Sähkö` (Electric)
- `engineStroke`: `any` (Any engine stroke), `twoStroke` (Two-stroke), `fourStroke` (Four-stroke)
- `sortBy`: `newest` (Newest ads), `oldest` (Oldest ads), `priceLowToHigh` (Price: low to high), `priceHighToLow` (Price: high to low), `yearNewest` (Model year: newest), `yearOldest` (Model year: oldest), `makeAndModel` (Make and model: A to Z), `makeAndModelZToA` (Make and model: Z to A)
- `regions`: `Ahvenanmaa`, `Etelä-Karjala`, `Etelä-Pohjanmaa`, `Etelä-Savo`, `Kainuu`, `Kanta-Häme`, `Keski-Pohjanmaa`, `Keski-Suomi`, `Kymenlaakso`, `Lappi`, `Pirkanmaa`, `Pohjanmaa`, `Pohjois-Karjala`, `Pohjois-Pohjanmaa`, `Pohjois-Savo`, `Päijät-Häme`, `Satakunta`, `Suomen ulkopuolella` (Outside Finland), `Uusimaa`, `Varsinais-Suomi`

## Rules

- `equipment` requires all listed items. Other lists keep ads matching any item.
- `boatStyles` exist only for `Moottorivene`, `Purjevene`, `Moottoripursi`, `Soutuvene` and `Troolari`.
- `engineMakes` misses many boat engine ads, which name the make only as the ad's own make. For engines, use `"boatTypes": ["Moottori"]` with `makes`.
