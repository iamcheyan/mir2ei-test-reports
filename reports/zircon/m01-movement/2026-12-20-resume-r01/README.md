# Zircon M01 movement follow-up

- Date: 2026-12-20 JST
- Client: Zircon GodotClient, PC default EI legacy UI
- Source: `qa/m01-resume-20261220` at `5972ac81752acb8b05466d4e3b6a52603efdee9e`
- Test data: ordinary QaAlpha on a disposable local loopback fixture. No production or remote data was used.

## T-05 scroll and Hexa Holy Stone

The ordinary player opened the EI inventory with `Q`. The inventory tooltip identified a Random Teleport Scroll with quantity `1/750`. Double clicking the same inventory cell produced the item change and teleport effects, and reopening the inventory showed that the scroll was gone. The player location changed from `(449,407)` to `(93,144)`.

The player then walked to a Hexa Holy Stone using ordinary direction keys. The player opened the stone dialog, cancelled with `Escape`, and remained in the same map and position. Reopening the dialog and choosing the first option charged 500 gold and changed the map to Border City `01`, with the arrival position `(456,217)`. The post teleport inventory screenshot shows 400 gold after the 500 gold fee.

The ordinary Bichon grocery NPC has `Freedom Pass` and Random Teleport Scroll goods in the current System.db. Scroll Of Town Portal exists as an ItemInfo but has no NPC good, and the game store is disabled. The return scroll step is recorded as a data limit and was not fabricated with an admin command or a database edit.

## T-04 focus boundary

`Tab` opened the full map overlay in the default EI client. One `Up` press while it was open left the overlay visible and the player coordinate unchanged. Closing the overlay returned to the world view. This is a narrow focus isolation result; the full big map entry and marker click matrix remains incomplete.

## T-03 second connection

The first real connection round trip remains the existing narrow PASS. A new `01 -> 01_001` route was blocked by the building and dynamic scene near the source. A separate `01 -> 0` route produced real movement responses but entered an outdoor monster area and reduced the ordinary player's HP to zero before a second `MapChanged`. T-03 remains incomplete and no teleport defect is claimed.

## Public screenshots

The screenshots show only the game UI, anonymous test character visuals, coordinates, map state, and item or NPC UI. Credentials, raw logs, and databases are not included.
