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

Version 1.0 of this proposal is complete and published: manifesto, full plan, primary sources, and reproducible simulations with a 315-test suite (see "Test the claims" below). The models indicate useful urban positioning under dense antenna geometry, rapid degradation with sparse rural geometry, and regional eLoran errors in the tens of metres under controlled noise assumptions — that eLoran figure is a direct consequence of the assumed noise premise (the assumed sigma reappearing as the result), not a measurement and not independent validation of a real network.

"100%" here means the package in code, documentation, and labelled emulation is complete. It does **not** mean Brazil has built it. Honest post-v1.0 limits:

- **No real supplier quotes** — costs are planning estimates, not procurement numbers.
- **No regulator reply** — no authority has adopted, funded, or scheduled this.
- **No measured sites or propagation** — Brazilian streets, buildings, vegetation, terrain, and interiors have not been measured; simulation is not measurement.
- **No physical pilots** — no city has run this in the field.

**This is a message in a bottle.** If you work in telecom, geodesy, aviation, civil defence, or public policy: take it, criticise it, measure it, build the next stage. Open an issue; the plan is stronger for criticism.

## Honest limits

- Current phones cannot receive eLoran through software alone; they lack the roughly 100 kHz antenna and receiver.
- Mobile antennas work best in cities and degrade in rural areas.
- FM/TV signals can help as coarse complements or research inputs, but current phones do not expose the raw measurements needed for precise pseudoranges.
- No single layer replaces GNSS everywhere. Resilience comes from layers that fail in different ways.
- Privacy is a design requirement: on-device calculation by default, no continuous location upload, signed assistance data, and visible uncertainty.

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

Sources for this section: Finnish and Baltic reports on hybrid
threats, undersea cables and satellite-navigation interference,
2023-2026; National Bank of Ukraine reports on wartime continuity,
2022-2025 (the same sources already cited in Pix Mesh).

## Test the claims

The repository includes reproducible simulations and unit tests:

```bash
python3 simulations/farol_sim.py
python3 -m unittest discover -s tests -v
```

Version 1.0 models indicate useful urban positioning under dense geometry and good range measurements, rapid degradation with sparse rural geometry, and regional eLoran errors in the tens of metres under controlled noise assumptions (again, the assumed noise premise restated as a result, not a measurement). These are planning models, not field measurements. Real pilots must measure Brazilian streets, buildings, vegetation, terrain, interiors, and coordinate errors.

## Call

Include a civil terrestrial layer in Brazil's national PNT Action Plan. Pilot mobile-antenna positioning in real cities and publish the results. Design the eLoran network. Harden national time. Build through public debate, interdepartmental governance, and public-private partnership with payment by measured performance.

**This is not about abandoning GNSS. It is about not being held hostage by it.**
