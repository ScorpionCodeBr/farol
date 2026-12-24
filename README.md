# Farol

**Knowing where we are, even when the sky fails.**

*Farol — resilient terrestrial positioning for Brazil (formerly TerraPNT Brazil).*

[Português brasileiro](README.pt-BR.md) · [Manifesto](docs/MANIFESTO.en.md) · [Full plan](docs/PLAN.en.md) · [Sources](docs/SOURCES.md) · [Simulation results](docs/SIMULATION_RESULTS.md)

Brazil depends on foreign satellite navigation for deliveries, road freight, ambulances, aviation, ports, agriculture, telecommunications, energy, finance, and public safety. A severe solar storm, electronic warfare, spoofing, or an extreme electromagnetic event could degrade that reference precisely when the country most needs coordination.

Farol is an open proposal for a layered civil terrestrial backup:

- **Cities:** positioning from mobile-network antennas, calculated preferably on the phone, with pre-downloaded offline maps, Wi-Fi, Bluetooth, and onboard sensors.
- **Wide territory and coast:** a Brazilian eLoran network for long-range position and time, using dedicated receivers and phone accessories first, with future device integration assessed honestly.
- **Aviation and critical corridors:** completion of terrestrial air-navigation redundancy and integration with ports and logistics corridors.
- **National time:** independent time distribution by fiber, eLoran, and stable local clocks, ending circular dependence on satellite timing.
- **Emergency layer:** civil radio, signals of opportunity, mesh nodes, and local beacons as complements — not magical substitutes.

## Status: v1.0 complete — and what that honestly means

Version 1.0 of this proposal is complete and published: manifesto, full plan, sources (primary legal and official texts alongside secondary studies and reporting, each labelled for what it is in `docs/SOURCES.md`), and reproducible simulations with a suite of 466 tests, a count the suite itself now verifies against this page (see "Test the claims" below). The models indicate useful urban positioning under dense antenna geometry, rapid degradation with sparse rural geometry, and regional eLoran errors in the tens of metres under controlled noise assumptions — that eLoran figure is a direct consequence of the assumed noise premise (the assumed sigma reappearing as the result), not a measurement and not independent validation of a real network.

"100%" here means the package in code, documentation, and labelled emulation is complete. It does **not** mean Brazil has built it. Honest post-v1.0 limits:

- **No real supplier quotes** — costs are planning estimates, not procurement numbers.
- **No service built, adopted, or authorized** — no authority has adopted, funded, or scheduled this, and an open civil eLoran service would need a new spectrum destination and authorization. This repository waits on nobody's reply; it is a proposal, complete on its own terms.
- **No measured sites or propagation** — Brazilian streets, buildings, vegetation, terrain, and interiors have not been measured; simulation is not measurement.
- **No physical pilots** — no city has run this in the field.

**This is a message in a bottle.** If you work in telecom, geodesy, aviation, civil defence, or public policy: take it, criticise it, measure it, build the next stage. Open an issue; the plan is stronger for criticism.

## Honest limits

- Current phones cannot receive eLoran through software alone; they lack the roughly 100 kHz antenna and receiver.
- Mobile antennas work best in cities and degrade in rural areas.
- FM/TV signals can help as coarse complements or research inputs, but current phones do not expose the raw measurements needed for precise pseudoranges.
- No single layer replaces GNSS everywhere. Resilience comes from layers that fail in different ways.
- Privacy is a design requirement: on-device calculation by default, no continuous location upload, signed assistance data, and visible uncertainty.
- Accuracy has conditions, and the headline must carry them: 30 m at the 80th percentile is a target for dense urban pilots and for eLoran corridors or ports with differential corrections and surveyed propagation, by day. National eLoran without differential corrections is hundreds of metres in honest planning, and the night service radius is smaller. The plan's metrics section separates the cases.
- The pulses themselves are not authenticated by signed files. The repository now emulates delayed-disclosure authentication that bounds and exposes a coherent local spoof after a short delay; a position computed before that delay is provisional, and fast integrity in real time remains an open problem, declared as one.
- Bands are Brazilian or they are nothing: LoRa and mesh only in the restricted-radiation segments of 902 MHz to 907.5 MHz and 915 MHz to 928 MHz (the European 868 MHz band and a full foreign preset do not serve), UWB only under its local application limits, and eLoran at 90 kHz to 110 kHz is allocated to radionavigation but destined today only to the Private Limited Service, secondary — an open civil service would need a new destination and authorization.
- Transmitters are not the programme. Pricing five-fold receivable service geometry (20, 31 or 54 stations, not a bare triple-coverage dozen), the eLoran, time and integration/pilot scope alone runs £442 million to £2,116 million over 20 years under stated assumptions in 2020 pounds — its high case crosses £1 billion in every scenario, £2.07 to £9.91 per inhabitant — and that scope still excludes aviation completion, the national mobile rollout, transition and equipment refresh. A sensitivity, not a Brazilian quote.

## Why now

Brazil has begun a national positioning, navigation, and timing process, and its aviation authority is deploying terrestrial redundancy for equipped aircraft. Emergency-call location exists. The country has dense urban mobile infrastructure, fiber, atomic time standards, and geodetic networks.

What it does not yet have publicly is a civil terrestrial layer that lets an ordinary citizen keep navigating by phone when satellite signals fail, or a Brazilian civil eLoran network. Other countries operate or are rebuilding low-frequency terrestrial systems. Brazil is not behind for lack of assets; it is behind for lack of integration, public decision, funding, and schedule.

## Hybrid-war resilience

The central question is **hybrid-war resilience**. Satellite position
and time can be attacked below open war: deliberate signal
interference (jamming), false signals that deceive the receiver
(spoofing), and sabotage of ground infrastructure make navigation
untrustworthy exactly when a country most needs to coordinate — and
the denial can itself be denied by its author. In northern Europe,
repeated satellite-navigation interference over the Baltic since
2023-2024, together with damage to undersea power and telecom cables
and sabotage cases, led Finland, Sweden and their neighbours to treat
continuity of essential services as civil preparedness, not technical
convenience. Ukraine shows the other extreme: under invasion,
continuity of critical services had to be engineered under fire,
because no degraded mode existed ready-made.

Farol is the position-and-time answer to that scenario: a fixed
terrestrial reserve under national control that keeps working if the
sky fails or is denied. No single link to cut, no foreign
constellation to depend on, and declared uncertainty instead of a
false position wearing the appearance of precision. As with Pix Mesh,
the degraded mode must be planned in peacetime, because in a crisis
there is no time to invent it.

Sources for this section, with links: the Finnish transport and
communications agency on satellite-navigation interference in 2024, https://www.traficom.fi/en/news/situational-picture-disturbances-satellite-navigation-finland-2024 ;
the Baltic Sea allies' joint statement on damaged undersea infrastructure, https://stm.dk/media/ndolltur/joint-statement-of-the-baltic-sea-nato-allies-summit.pdf ;
and the National Bank of Ukraine on its blackout-proof branch network, https://p4.bank.gov.ua/en/news/all/mapa-viddilen-mereji-power-banking-teper-u-diyi .

## Test the claims

You need Python 3.12 or newer (the version this suite is run on) and nothing else — no packages to install, no network, no account. On Linux or macOS the command is usually `python3`; on Windows it is usually `py -3` (the Python launcher), because `python3` there often opens a store page instead of running anything. From the repository folder:

```bash
python3 simulations/farol_authentication.py   # seconds: spoofing exposed after the delay
python3 simulations/farol_programme_cost.py   # seconds: eLoran+time+pilots scope, per inhabitant
python3 -m unittest discover -s tests         # the full suite; minutes, not seconds
python3 simulations/farol_sim.py --help       # the large simulation set, explained first
python3 -m unittest discover -s tests -p "test_repository_audit.py"  # seconds: links, parity, claims, no personal data
python3 simulations/farol_sim.py --only holdover_hours  # one simulation section, not all of them
```
Success looks like this: the first two commands print a short JSON document each and exit without an error; the suite ends with a line like `Ran 466 tests` followed by `OK`. The full suite and `farol_sim.py` without arguments take minutes on a modest machine — that is expected, not a hang; start with the two short modules. If a command is not found, Python is missing or, on Windows, you need `py -3` in place of `python3` in every line above.

You do not have to run everything to check one table. `python3 simulations/farol_sim.py --list` prints the 315 section names, and `--only holdover_hours` runs just that section (repeat `--only` for several); most sections take milliseconds, a mistyped name is a clean error suggesting the closest match, and absurd work requests are refused up front under declared caps of 200,000 Monte Carlo trials and 10,000 solver iterations, far above every default. Response speed is treated as a quality and, for the receiver, as a security property: repeated garbage disclosures, disclosures for intervals already settled, and the disclosure that ends a jamming run no longer cost unbounded hashing, and absurd magnitudes are refused without being formatted. The honest remainder is that a distinct garbage key far from the nearest trusted key still costs one hash per interval of gap, because telling it from the genuine key is that hashing — a real receiver needs radio-layer rate limiting, short chains or signed checkpoints, and no receiver-side budget is used here because it would let garbage block the genuine disclosure.

Version 1.0 models indicate useful urban positioning under dense geometry and good range measurements, rapid degradation with sparse rural geometry, and regional eLoran errors in the tens of metres under controlled noise assumptions (again, the assumed noise premise restated as a result, not a measurement). These are planning models, not field measurements. Real pilots must measure Brazilian streets, buildings, vegetation, terrain, interiors, and coordinate errors.

## Call

Include a civil terrestrial layer in Brazil's national PNT Action Plan. Pilot mobile-antenna positioning in real cities and publish the results. Design the eLoran network. Harden national time. Build through public debate, interdepartmental governance, and public-private partnership with payment by measured performance.

**This is not about abandoning GNSS. It is about not being held hostage by it.**
