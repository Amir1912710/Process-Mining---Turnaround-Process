# BER MSc - Empirical Arrival Demand - 2026-11-01

Source file: `BER_MSc_2026-11-01_calibrated.ocpn`  
SHA-256: `5e4f3b2d1e14d039a71a19a167601b195988ce60a4ec136b1b8417dc8ef0d08d`

## Metadata

- **name**: BER MSc - Empirical Arrival Demand - 2026-11-01
- **description**: MSc derivative of Istvan Koren's Airport Ground Handling (Extended). Finite BER same-aircraft paired demand; literature-informed single-aisle service times. NOT a validated digital twin. Layout, resource capacities, weather and remaining process times are inherited fictional assumptions. Six parallel handling threads. Input timestamps are airborne boundary proxies, not ALDT/AIBT. Departure observations are external evaluation targets, never simulator timing inputs. See README and the companion *_manifest.json. v2.2: BER 00:00-05:00 local-time night ban at pushback clearance only; schedule binding=std (STD from linked A-CDM records).
- **authors**: ["István Koren", "Amir (MSc study adaptation)"]
- **version**: 2.2-ber-policy-schedule
- **license**: MIT
- **created**: 2026-08-11T22:42:27.446Z
- **modified**: 2026-10-06T05:30:17.523Z
- **generator**: OCPN Studio 0.8.4

## Simulation settings

- epoch: `2026-11-01T00:00:00+00:00`
- stepsPerRun: `1000`
- animationDelayMs: `0`
- simulationEpoch: `2026-11-01T00:00:00+00:00`
- endTimeMs: `168071000`
- keepAwakeWhileRunning: `True`

## Colour sets (37)

| Name | Timed | Definition |
|---|---|---|
| UNIT | True | `colset UNIT = unit timed;` |
| BOOL |  | `colset BOOL = bool;` |
| INT |  | `colset INT = int;` |
| REAL |  | `colset REAL = real;` |
| STRING |  | `colset STRING = string;` |
| Aircraft | True | `colset Aircraft = record id: STRING * typeCode: STRING * codeLetter: STRING * body: STRING * seats: INT * fuelCapL: INT * airline: STRING timed;` |
| Flight | True | `colset Flight = record id: STRING * callsign: STRING * airline: STRING * carrierType: STRING * direction: STRING * schengen: BOOL * station: STRING * pax: INT * prm: INT * sectorMin: INT * aircraft: Aircraft * studyCase: STRING * pairedCallsign: STRING * pairedDestination: STRING * inputBasis: STRING * contextBasis: STRING * stdMs: INT timed;` |
| Stand | True | `colset Stand = record id: STRING * pier: STRING * contact: BOOL * maxCode: STRING * schengen: STRING * hydrant: BOOL * x: INT * y: INT * taxiIn: INT * taxiOut: INT timed;` |
| Runway | True | `colset Runway = record id: STRING * name: STRING * lengthM: INT timed;` |
| TaxiSegment | True | `colset TaxiSegment = record id: STRING * name: STRING * kind: STRING timed;` |
| Turnaround | True | `colset Turnaround = record id: STRING * arr: Flight * dep: Flight * stand: Stand * upliftL: INT * nUlds: INT * nDepUlds: INT * ulds: ULDs * hold: STRING * needCater: BOOL * needWater: BOOL timed;` |
| ULD | True | `colset ULD = record id: STRING * kind: STRING * tareKg: REAL * maxKg: REAL timed;` |
| ULDs |  | `colset ULDs = list ULD;` |
| PRMPax | True | `colset PRMPax = record id: STRING * flight: STRING * assist: STRING * phase: STRING timed;` |
| Fueller | True | `colset Fueller = record id: STRING * kind: STRING * rateLpm: INT * tankL: INT * loadL: INT * x: INT * y: INT timed;` |
| Bus | True | `colset Bus = record id: STRING * cap: INT * x: INT * y: INT timed;` |
| Ambulift | True | `colset Ambulift = record id: STRING * x: INT * y: INT timed;` |
| PRMAgent | True | `colset PRMAgent = record id: STRING * x: INT * y: INT timed;` |
| CateringTruck | True | `colset CateringTruck = record id: STRING * x: INT * y: INT timed;` |
| CleaningTeam | True | `colset CleaningTeam = record id: STRING * size: INT * x: INT * y: INT timed;` |
| Loader | True | `colset Loader = record id: STRING * kind: STRING * x: INT * y: INT timed;` |
| RampTeam | True | `colset RampTeam = record id: STRING * size: INT * x: INT * y: INT timed;` |
| ServiceTruck | True | `colset ServiceTruck = record id: STRING * x: INT * y: INT timed;` |
| PushbackTug | True | `colset PushbackTug = record id: STRING * maxCode: STRING * x: INT * y: INT timed;` |
| DeicingTruck | True | `colset DeicingTruck = record id: STRING * fluidL: INT * x: INT * y: INT timed;` |
| TurnCount | True | `colset TurnCount = product Turnaround * INT timed;` |
| TurnRunway | True | `colset TurnRunway = product Turnaround * Runway timed;` |
| TurnSeg | True | `colset TurnSeg = product Turnaround * TaxiSegment timed;` |
| FlightStand | True | `colset FlightStand = product Flight * Stand timed;` |
| TurnFueller | True | `colset TurnFueller = product Turnaround * Fueller timed;` |
| TurnBus | True | `colset TurnBus = product Turnaround * Bus timed;` |
| TurnCatering | True | `colset TurnCatering = product Turnaround * CateringTruck timed;` |
| TurnCleaning | True | `colset TurnCleaning = product Turnaround * CleaningTeam timed;` |
| TurnRamp | True | `colset TurnRamp = product Turnaround * RampTeam * Loader timed;` |
| TurnService | True | `colset TurnService = product Turnaround * ServiceTruck timed;` |
| TurnTug | True | `colset TurnTug = product Turnaround * PushbackTug timed;` |
| TurnDeicer | True | `colset TurnDeicer = product Turnaround * DeicingTruck timed;` |

## Variables (24)

| Variable | Colour set |
|---|---|
| u | UNIT |
| k | INT |
| n | INT |
| fl | Flight |
| ac | Aircraft |
| tr | Turnaround |
| trd | Turnaround |
| st | Stand |
| rw | Runway |
| sg | TaxiSegment |
| sg2 | TaxiSegment |
| pool | ULDs |
| prm | PRMPax |
| fu | Fueller |
| bus | Bus |
| amb | Ambulift |
| agt | PRMAgent |
| cat | CateringTruck |
| cln | CleaningTeam |
| rmp | RampTeam |
| ldr | Loader |
| svc | ServiceTruck |
| tug | PushbackTug |
| dei | DeicingTruck |

## Priorities

- {"id": "prio-high", "name": "P_HIGH", "level": 100}
- {"id": "prio-normal", "name": "P_NORMAL", "level": 1000}
- {"id": "prio-low", "name": "P_LOW", "level": 10000}

## Functions (42)

Full code is in `functions.rhai`.

### `dist_m`

```rust
fn dist_m(x1, y1, x2, y2) {
    // Straight-line apron distance in metres. Service roads are not straight, so
    // callers apply a routing factor on top.
    let dx = x2.to_float() - x1.to_float();
    let dy = y2.to_float() - y1.to_float();
    (dx * dx + dy * dy).sqrt()
}
```

### `drive_min`

```rust
fn drive_min(x1, y1, x2, y2) {
    // Ground-vehicle driving time between two apron positions. Apron service roads
    // are speed-limited (30 km/h, less near stands); 22 km/h average = 367 m/min.
    // 1.35 routing factor for the road layout, plus positioning/chocking at the stand.
    let d = dist_m(x1, y1, x2, y2) * 1.35;
    // Already standing at the aircraft (e.g. an ambulift making a second trip for the
    // next assisted passenger): no repositioning, just the manoeuvre onto the sill.
    if d < 50.0 { return 0.2; }
    let t = d / 367.0 + 1.5;
    if t < 1.0 { 1.0 } else { t }
}
```

### `drive_sec_between`

```rust
fn drive_sec_between(x1, y1, x2, y2) {
    // Driving time in seconds, so it can be added to service durations before being
    // wrapped in a single delay_sec(...) on the arc.
    (drive_min(x1, y1, x2, y2) * 60.0).to_int()
}
```

### `code_rank`

```rust
fn code_rank(c) {
    // ICAO aerodrome reference code letter as an ordinal, so stand/tug capability
    // can be compared against the aircraft that needs it.
    if c == "A" { 1 } else if c == "B" { 2 } else if c == "C" { 3 }
    else if c == "D" { 4 } else if c == "E" { 5 } else { 6 }
}
```

### `stand_fits`

```rust
fn stand_fits(st, ac, schengen) {
    // Route/Schengen status is missing for many cases: do not fabricate a classification.
    // Study scenario disables border segregation; physical code compatibility remains.
    let sr = code_rank(st.maxCode);
    let ar = code_rank(ac.codeLetter);
    sr >= ar && sr <= ar + 1
}
```

### `runway_fits`

```rust
fn runway_fits(rw, ac) {
    // Take-off run required: regional/narrow-bodies work off the shorter runway,
    // wide-bodies and the A380 need the long one.
    let need = if ac.body == "regional" { 1800 }
               else if ac.body == "narrow" { 2400 }
               else if ac.body == "wide" { 3000 }
               else { 3300 };
    rw.lengthM >= need
}
```

### `uplift_l`

```rust
fn uplift_l(body, sector_min) {
    // Trip fuel plus reserves (contingency + alternate + final reserve ~ 12% + fixed).
    // Cruise burn per minute: E190/ATR ~ 22 L, A320/B738 ~ 42 L, A330/B789 ~ 125 L, A380 ~ 220 L.
    let burn = if body == "regional" { 22.0 }
               else if body == "narrow" { 42.0 }
               else if body == "wide" { 125.0 }
               else { 220.0 };
    let trip = burn * sector_min.to_float();
    (trip * 1.12 + 1200.0).to_int()
}
```

### `accept_lpm`

```rust
fn accept_lpm(body) {
    // What the aircraft itself will take through its single-point refuelling coupling.
    // A narrow-body accepts far less than a hydrant dispenser can deliver, so on those
    // the aircraft is the bottleneck; on a wide-body the dispenser type starts to matter.
    if body == "regional" { 700 }
    else if body == "narrow" { 1100 }
    else if body == "wide" { 3000 }
    else { 4000 }
}
```

### `fuel_sec`

```rust
fn fuel_sec(litres, rate_lpm, body, carrier_type) {
    if body == "narrow" {
        let m = if carrier_type == "low" { gamma(1.1, 21.32) - 11.75 } else { 2.0 + gamma(9.12, 1.64) };
        if m < 3.0 { m = 3.0; }
        return (m * 60.0 * svc_scale(carrier_type)).to_int();
    }
    let acc = accept_lpm(body);
    let rate = if rate_lpm < acc { rate_lpm } else { acc };
    ((4.0 + litres.to_float() / rate.to_float() + 3.0) * 60.0).to_int()
}
```

### `deboard_sec`

```rust
fn deboard_sec(body, pax, contact, carrier_type) {
    if body == "narrow" {
        let m = if carrier_type == "low" { gamma(0.21, 49.83) - 5.29 } else { gamma(1.46, 2.71) };
        if m < 1.0 { m = 1.0; }
        return (m * 60.0 * svc_scale(carrier_type)).to_int();
    }
    let rate = if body == "regional" { 15.0 } else if body == "wide" { 35.0 } else { 50.0 };
    if !contact { rate = rate * 1.35; }
    ((2.0 + pax.to_float() / rate) * 60.0).to_int()
}
```

### `board_sec`

```rust
fn board_sec(body, pax, contact, carrier_type) {
    if body == "narrow" {
        let m = if carrier_type == "low" { gamma(0.63, 30.7) - 10.61 } else { gamma(1.45, 11.0) };
        if m < 2.0 { m = 2.0; }
        return (m * 60.0 * svc_scale(carrier_type)).to_int();
    }
    let rate = if body == "regional" { 11.0 } else if body == "wide" { 22.0 } else { 30.0 };
    if !contact { rate = rate * 1.2; }
    ((4.0 + pax.to_float() / rate) * 60.0).to_int()
}
```

### `bus_sec`

```rust
fn bus_sec(pax, cap) {
    // Apron bus transfer between the terminal and a remote stand. Two or three buses
    // are dispatched to the same aircraft and run their loads concurrently, so the
    // transfer costs a whole cycle per *wave* of buses, not per bus run.
    let runs = (pax + cap - 1) / cap;
    if runs < 1 { runs = 1; }
    let parallel = if runs > 2 { 3 } else { 2 };
    let waves = (runs + parallel - 1) / parallel;
    (waves.to_float() * 7.0 * 60.0).to_int()
}
```

### `prm_sec`

```rust
fn prm_sec(contact) {
    // One assisted passenger. At a contact stand an agent with an aisle/transit chair
    // takes ~2 min; at a remote stand the ambulift has to be raised to the door sill
    // and lowered again, ~4 min per passenger.
    let per = if contact { 2.0 } else { 4.0 };
    (per * 60.0).to_int()
}
```

### `clean_sec`

```rust
fn clean_sec(body, carrier_type) {
    if body == "narrow" {
        let m = if carrier_type == "low" { weibull(6.76, 2.16) } else { 5.0 + weibull(6.76, 2.16) };
        return (m * 60.0 * svc_scale(carrier_type)).to_int();
    }
    let base = if body == "regional" { 300 } else if body == "wide" { 1200 } else { 1800 };
    let spread = if carrier_type == "low" { discrete(60, 300) } else { discrete(420, 900) };
    base + spread
}
```

### `cater_sec`

```rust
fn cater_sec(body, sector_min, carrier_type) {
    if body == "narrow" {
        let m = if carrier_type == "low" { normal(7.0, 7.84) } else { weibull(17.37, 2.18) };
        if m < 1.0 { m = 1.0; }
        return (m * 60.0 * svc_scale(carrier_type)).to_int();
    }
    let base = if body == "regional" { 240 } else if body == "wide" { 1080 } else { 1500 };
    let extra = if sector_min > 300 { discrete(600, 1200) } else { discrete(60, 300) };
    base + extra
}
```

### `hold_kind`

```rust
fn hold_kind(type_code, carrier_type) {
    // Whether the hold takes containers at all is a property of the airframe, not of
    // its size class. The 737 family has no containerised hold - the cross-section is
    // too small for LD-type containers - so every bag goes in loose off a belt loader,
    // and the same is true of the regional jets and turboprops. The A320 family *can*
    // take the reduced-height LD3-45 (AKH) container and network carriers use it, while
    // the low-cost operators bulk-load to avoid the container handling.
    if type_code == "A333" || type_code == "B789" || type_code == "A388" { return "container"; }
    if type_code == "A320" || type_code == "A321" {
        return if carrier_type == "low" { "bulk" } else { "container" };
    }
    "bulk"
}
```

### `uld_count`

```rust
fn uld_count(hold, body, pax) {
    // Bulk-loaded aircraft carry no containers at all: the unit of handling is the
    // individual bag, so there is nothing here to become a ULD object.
    if hold == "bulk" { return 0; }
    let base = if body == "wide" { 12 } else if body == "superheavy" { 22 } else { 3 };
    base + pax / 60
}
```

### `uld_fits`

```rust
fn uld_fits(kind, body) {
    // A container's type belongs to the box. The A320 family only takes the
    // reduced-height LD3-45 (AKH); wide-bodies take full-height LD3 (AKE) and PMC pallets.
    if body == "wide" || body == "superheavy" { kind == "AKE" || kind == "PMC" }
    else { kind == "AKH" }
}
```

### `pick_ulds`

```rust
fn pick_ulds(boxes, body, n) {
    // Which physical containers this turnaround handles. Boxes are drawn from the
    // airport's pool and stay in it, so the same container is worked by many flights
    // across a run instead of being invented once and discarded.
    let out = [];
    if n <= 0 { return out; }
    let len = boxes.len();
    if len == 0 { return out; }
    let start = discrete(0, len - 1);
    let i = 0;
    while i < len {
        if out.len() >= n { break; }
        let b = boxes[(start + i) % len];
        if uld_fits(b.kind, body) { out.push(b); }
        i += 1;
    }
    out
}
```

### `loader_fits`

```rust
fn loader_fits(loader_kind, hold) {
    // Loose bags come off a belt loader; containers need a high loader that lifts the
    // whole ULD to the sill. Neither can do the other's job.
    if hold == "bulk" { loader_kind == "belt" } else { loader_kind == "container" }
}
```

### `hold_sec`

```rust
fn hold_sec(hold, pax, ulds, loading) {
    // A bulk hold is worked bag by bag off a belt loader, so it scales with the number
    // of bags; a containerised hold moves a few big boxes with a high loader. Loading
    // is slower than unloading in both cases - bags have to be stacked and secured.
    if hold == "bulk" {
        let per = if loading { 2.6 } else { 2.1 };
        (180.0 + pax.to_float() * 1.3 * per).to_int()
    } else {
        let per = if loading { 115.0 } else { 95.0 };
        (240.0 + ulds.to_float() * per).to_int()
    }
}
```

### `hash01`

```rust
fn hash01(n) {
    // Deterministic pseudo-random value in [0,1) from an integer. Weather has to be a
    // function of *time*, not a fresh draw per flight: otherwise two aircraft pushing
    // back a minute apart get their own private weather.
    let x = (n * 1103515245 + 12345) & 2147483647;
    x = (x ^ (x >> 16)) * 40503;
    x = x & 2147483647;
    (x % 100000).to_float() / 100000.0
}
```

### `smooth_noise`

```rust
fn smooth_noise(pos, seed) {
    // Value noise: pick a random value per whole unit of `pos` and interpolate between
    // them with a smoothstep. The result is continuous and autocorrelated, so the signal
    // drifts instead of jumping - which is what makes a cold spell a spell.
    let i = pos.floor();
    let f = pos - i;
    let a = hash01(i.to_int() * 7919 + seed);
    let b = hash01((i.to_int() + 1) * 7919 + seed);
    let s = f * f * (3.0 - 2.0 * f);
    a + (b - a) * s
}
```

### `seasonal_mean_c`

```rust
fn seasonal_mean_c(t) {
    // Monthly mean temperatures for a continental Central-European climate.
    // Index 0 is unused; month() returns 1-12.
    let means = [1.5, 0.2, 2.0, 6.5, 12.0, 17.0, 20.5, 22.5, 22.0, 17.0, 11.5, 5.5, 1.5];
    means[month(t)]
}
```

### `diurnal_c`

```rust
fn diurnal_c(t) {
    // Daily cycle: coldest shortly before sunrise, warmest mid-afternoon. This is what
    // puts de-icing on the morning bank and leaves the afternoon departures alone.
    let h = hour_of_day(t).to_float() + minute_of_hour(t).to_float() / 60.0;
    4.2 * ((h - 15.0) * 0.2618).cos()
}
```

### `temp_anomaly_c`

```rust
fn temp_anomaly_c(t) {
    // Departure from the seasonal norm: a slow term for air masses that sit over the
    // region for the best part of a week, plus a faster day-scale term. Both are
    // continuous in time, so the daily mean moves by about 1.5 K from one day to the
    // next and never by twenty.
    let d = t.to_float() / 86400000.0;
    let slow = (smooth_noise(d / 5.5, 11) - 0.5) * 2.0;
    let fast = (smooth_noise(d / 1.2, 29) - 0.5) * 2.0;
    slow * 5.5 + fast * 3.2
}
```

### `temp_c`

```rust
fn temp_c(t) {
    // Observed BER 2 m temperature (Open-Meteo archive), hourly, starting 24 h before the epoch.
    let tc = [8.2,8.1,7.9,7.1,7.9,7.9,8.0,8.3,9.2,9.9,10.7,11.1,11.4,11.2,11.1,10.3,9.3,8.3,8.0,7.6,6.6,6.2,5.9,5.8,6.5,6.2,5.9,5.6,5.3,4.9,5.0,5.6,6.2,7.1,8.4,9.5,10.0,10.0,9.8,9.5,8.7,8.1,7.8,7.2,7.2,6.8,6.4,6.5,6.3,5.6,5.8,5.8,5.8,5.5,5.6,5.9,6.6,7.5,8.5,9.2,9.3,9.1,8.6,8.2,7.5,7.2,7.1,6.9,6.6,6.4,6.0,6.0,5.3,5.1,4.3,3.9,3.9,3.6,3.8,4.5,5.7,7.1,7.5,8.4,9.4,9.2,8.8,7.0,5.3,4.8,4.6,3.9,3.4,3.5,3.6,4.1,5.3,5.8,6.2,6.4,6.3,5.8,5.6,5.6,6.5,7.3,8.3,8.9,9.1,9.3,9.0,8.5,8.0,8.0,7.4,6.8,6.1,5.6,5.3,4.5,4.8,4.0,3.6,3.3,2.9,2.4,1.5,2.1,3.7,5.4,7.2,8.7,9.0,9.3,9.0,7.2,5.5,4.8,3.7,3.1,2.7,2.2,1.9,1.5];
    let i = t / 3600000 + 24;
    if i < 0 { i = 0; }
    if i >= tc.len() { i = tc.len() - 1; }
    tc[i]
}
```

### `precip_at`

```rust
fn precip_at(t) {
    // Observed BER precipitation >= 0.1 mm/h or snowfall (Open-Meteo archive).
    let pw = [1,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0];
    let i = t / 3600000 + 24;
    if i < 0 { i = 0; }
    if i >= pw.len() { i = pw.len() - 1; }
    pw[i] == 1
}
```

### `needs_deicing`

```rust
fn needs_deicing(t) {
    // De-icing is a property of the weather at that moment, not of the individual
    // flight: inside a frost or snow event essentially every departure is treated,
    // outside one essentially none. Precipitation at or below freezing contaminates
    // the wing; a damp, clear, hard-frost night deposits enough to need a spray too,
    // while a dry cold snap leaves the aircraft clean.
    let temp = temp_c(t);
    if temp > 3.0 { return false; }
    if precip_at(t) && temp <= 1.0 { return true; }
    let d = t.to_float() / 86400000.0;
    smooth_noise(d / 1.3, 137) > 0.55 && temp <= -2.0
}
```

### `demand_weight`

```rust
fn demand_weight(h) {
    // Hourly *arrival* demand at a based-fleet airport. The 05:00-08:00 wave is a
    // departure bank - aircraft that night-stopped leaving on their first rotation -
    // so arrivals only build from mid-morning and peak late in the evening as the
    // fleet comes home. 00:01-05:00 is the night ban; what little moves then is a
    // permitted exception.
    if h < 5 { 0.04 }
    else if h < 6 { 0.15 }
    else if h < 8 { 0.85 }
    else if h < 11 { 1.35 }
    else if h < 16 { 1.05 }
    else if h < 20 { 1.30 }
    else if h < 23 { 1.60 }
    else { 1.05 }
}
```

### `in_night_ban`

```rust
fn in_night_ban(t) {
    // BER core night window, local time = UTC + 1 h (CET).
    hour_of_day(t + 3600000) < 5
}
```

### `curfew_delay`

```rust
fn curfew_delay(base) {
    let due = current_time() + base;
    if !in_night_ban(due) { return base; }
    let loc = due + 3600000;
    let midnight_loc = loc - hour_of_day(loc) * 3600000 - minute_of_hour(loc) * 60000 - second_of_minute(loc) * 1000;
    // Reopen at 05:00 local, spread over the first 30 minutes.
    let open = midnight_loc + 5 * 3600000 + discrete(0, 1800) * 1000 - 3600000;
    open - current_time()
}
```

### `interarrival_sec`

```rust
fn interarrival_sec(t) {
    // About 175 arrivals a day (350 movements), shaped by the hourly demand profile.
    // The base interval is scaled by the profile's mean weight (0.933) so the weighted
    // day sums to the target instead of falling short of it.
    //
    // The profile describes when aircraft *land*, but what is being scheduled here is
    // when the flight plan is filed - one sector earlier. Evaluating the weight at the
    // expected landing time instead of now is what puts the evening peak in the evening
    // rather than after midnight.
    let mean = 461.0 / demand_weight(hour_of_day(t + 125 * 60000));
    let s = exponential(1.0 / mean).to_int();
    if s < 45 { 45 } else { s }
}
```

### `load_factor`

```rust
fn load_factor(t, carrier_type) {
    // How full a flight is has a large systematic component - the airline's business
    // model, the season, the day of the week, the time of day - and only a modest
    // per-flight residual. Drawing the whole thing per flight, as a flat uniform, makes
    // a wet Tuesday in February look exactly like a Saturday in August.
    let base = if carrier_type == "low" { 0.905 } else { 0.820 };

    // Leisure-driven seasonality: a July/August peak, a February trough.
    // Index 0 unused; month() returns 1-12.
    let seasonal = [0.0, -0.065, -0.075, -0.030, 0.000, 0.015, 0.038, 0.055, 0.050, 0.025, 0.000, -0.045, -0.015];
    // Friday and Sunday carry the weekend traffic; midweek is thinner. day_of_week()
    // returns 0 for Sunday.
    let weekday = [0.020, -0.020, -0.035, -0.035, -0.005, 0.035, 0.010];
    // First and last departures of the day are the ones travellers fill first.
    let h = hour_of_day(t);
    let daily = if h < 8 { 0.030 } else if h < 11 { 0.005 }
                else if h < 16 { -0.030 } else if h < 20 { 0.010 } else { 0.030 };

    // normal(mean, variance) - 0.003025 is a standard deviation of 5.5 points.
    let lf = base + seasonal[month(t)] + weekday[day_of_week(t)] + daily + normal(0.0, 0.003025);
    if lf > 0.99 { lf = 0.99; }
    if lf < 0.42 { lf = 0.42; }
    lf
}
```

### `pick_weighted`

```rust
fn pick_weighted(items) {
    // Weighted draw from an array of maps carrying a "w" weight.
    let total = 0;
    for it in items { total += it.w; }
    let r = discrete(1, total);
    let acc = 0;
    for it in items {
        acc += it.w;
        if r <= acc { return it; }
    }
    items[items.len() - 1]
}
```

### `airlines`

```rust
fn airlines() {
    // Fictitious carriers, as in the original Airport Ground Handling example.
    [
        #{ w: 22, name: "BorealJet",        carrierType: "low",  acronym: "BJ" },
        #{ w: 14, name: "EmberAir",         carrierType: "low",  acronym: "EA" },
        #{ w:  9, name: "FableFly",         carrierType: "low",  acronym: "FF" },
        #{ w:  7, name: "OrchidJet",        carrierType: "low",  acronym: "OJ" },
        #{ w:  6, name: "QuartzAir",        carrierType: "low",  acronym: "QA" },
        #{ w: 10, name: "AuroraSkies Air",  carrierType: "full", acronym: "AS" },
        #{ w:  8, name: "Cobalt Wings",     carrierType: "full", acronym: "CW" },
        #{ w:  7, name: "DawnLine Airways", carrierType: "full", acronym: "DL" },
        #{ w:  6, name: "HorizonVale Air",  carrierType: "full", acronym: "HV" },
        #{ w:  5, name: "LumenWings",       carrierType: "full", acronym: "LW" },
        #{ w:  4, name: "SilverKite",       carrierType: "full", acronym: "SK" },
        #{ w:  2, name: "Nimbus Coast",     carrierType: "full", acronym: "NC" }
    ]
}
```

### `stations`

```rust
fn stations(schengen, long_haul) {
    if long_haul {
        return ["Dubai", "Doha", "New York JFK", "Seoul Incheon", "Beijing", "Shanghai Pudong", "Toronto"];
    }
    if schengen {
        ["Vienna", "Munich", "Frankfurt", "Paris CDG", "Amsterdam", "Milan Malpensa", "Madrid",
         "Berlin", "Zurich", "Brussels", "Copenhagen", "Stockholm Arlanda", "Warsaw", "Prague", "Lisbon"]
    } else {
        ["London Luton", "London Gatwick", "Dublin", "Istanbul", "Belgrade", "Bucharest",
         "Kyiv", "Tel Aviv", "Skopje", "Tirana", "Manchester", "Edinburgh"]
    }
}
```

### `airline_of`

```rust
fn airline_of(name) {
    // The operator is a property of the airframe, so callsign and carrier type are
    // looked up from it rather than drawn again per leg.
    for a in airlines() { if a.name == name { return a; } }
    airlines()[0]
}
```

### `make_flight`

```rust
fn make_flight(seq, dir, ac, schengen, long_haul) {
    let al = airline_of(ac.airline);
    // One scheduled flight leg. Load factors run high at a leisure-heavy airport;
    // PRM demand is ~1.1% of passengers (ACI Europe reports ~1% and rising).
    let sector = if long_haul { discrete(430, 700) } else { discrete(55, 195) };
    let pax = (ac.seats.to_float() * load_factor(current_time(), al.carrierType)).to_int();
    let prm = poisson(pax.to_float() * 0.011);
    let sts = stations(schengen, long_haul);
    #{
        id: dir + "-" + seq,
        callsign: al.acronym + to_string(discrete(100, 999)),
        airline: al.name,
        carrierType: al.carrierType,
        direction: dir,
        schengen: schengen,
        station: sts[discrete(0, sts.len() - 1)],
        pax: pax,
        prm: prm,
        sectorMin: sector,
        aircraft: ac
    }
}
```

### `sched_wait`

```rust
fn sched_wait(std) {
    if std <= 0 { return 0; }
    let w = std - current_time();
    if w > 0 { w } else { 0 }
}
```

### `svc_scale`

```rust
fn svc_scale(carrier_type) { if carrier_type == "low" { 1.3 } else { 1.0 } }
```

### `bag_sec`

```rust
fn bag_sec(hold, pax, ulds, loading, body, carrier_type) {
    if body == "narrow" {
        let m = if loading {
            if carrier_type == "low" { gamma(3.85, 0.83) + 1.95 } else { gamma(1.24, 12.49) }
        } else {
            if carrier_type == "low" { gamma(1.9, 2.61) + 0.99 } else { gamma(1.24, 8.95) }
        };
        if m < 1.0 { m = 1.0; }
        return (m * 60.0 * svc_scale(carrier_type)).to_int();
    }
    hold_sec(hold, pax, ulds, loading)
}
```

## Net: BER Study (inherited resource layout)

20 places, 8 transitions, 46 arcs.

### Places

| Id | Name | Colour set | Port | Initial marking |
|---|---|---|---|---|
| p-runways | Runways Available | Runway |  | `[{"id":"RWY-13R","name":"13R/31L","lengthM":3009},{"id":"RWY-13L","name":"13L/31R","lengthM":3707}]` |
| p-stands | Stands Available | Stand |  | `[{"id":"A1","pier":"A","contact":true,"maxCode":"C","schengen":"S","hydrant":true,"x":260,"y":180,"taxiIn":2,"taxiOut":3},{"id":"A2","pier":"A","contact":true,"maxCode":"C","schengen":"S","hydrant":true,"x":338,"y":180,"taxiIn":2,"taxiOut":3},{"id":"A3","pier":"A","contact":true,"maxCode":"C","schen ...` |
| p-twy-main | Taxiway A Segments | TaxiSegment |  | `[{"id":"TWY-A1","name":"Taxiway A (north)","kind":"main"},{"id":"TWY-A2","name":"Taxiway A (mid)","kind":"main"},{"id":"TWY-A3","name":"Taxiway A (south)","kind":"main"}]` |
| p-twy-apron-in | Apron Entry Lanes (inbound) | TaxiSegment |  | `[{"id":"TWY-E","name":"Apron entry east","kind":"apron-in"},{"id":"TWY-W","name":"Apron entry west","kind":"apron-in"}]` |
| p-twy-apron-out | Apron Exit Lanes (outbound) | TaxiSegment |  | `[{"id":"TWY-F","name":"Apron exit east","kind":"apron-out"},{"id":"TWY-V","name":"Apron exit west","kind":"apron-out"}]` |
| p-fleet | Fleet Available | Aircraft |  | `[{"id":"ICAO24-4bb863","typeCode":"A20N","codeLetter":"C","body":"narrow","seats":180,"fuelCapL":26730,"airline":"Pegasus Airlines"},{"id":"ICAO24-4bab30","typeCode":"B739","codeLetter":"C","body":"narrow","seats":215,"fuelCapL":26020,"airline":"Turkish Airlines"},{"id":"ICAO24-44028c","typeCode":"A ...` |
| p-approach | Inbound Flights | Flight |  |  |
| p-inblock | Aircraft On Stand | Turnaround |  |  |
| p-cabin-in | Cabin Thread | Turnaround |  |  |
| p-hold-in | Hold Thread | Turnaround |  |  |
| p-fuel-in | Fuel Thread | Turnaround |  |  |
| p-svc-in | Cabin Service Thread | Turnaround |  |  |
| p-cater-in | Catering Thread | Turnaround |  |  |
| p-plan-in | Departure Planning Thread | Turnaround |  |  |
| p-join | Turnaround Progress | TurnCount |  |  |
| p-thread-done | Thread Completed | Turnaround |  |  |
| p-ready | Turnaround Complete | Turnaround |  |  |
| p-departed | Departed Flights | Flight |  |  |
| p-prm-arr | PRM in Terminal | PRMPax |  |  |
| p-uld-pool | Container Pool | ULDs |  | `[[{"id":"AKH-001","kind":"AKH","tareKg":82,"maxKg":1134},{"id":"AKH-002","kind":"AKH","tareKg":82,"maxKg":1134},{"id":"AKH-003","kind":"AKH","tareKg":82,"maxKg":1134},{"id":"AKH-004","kind":"AKH","tareKg":82,"maxKg":1134},{"id":"AKH-005","kind":"AKH","tareKg":82,"maxKg":1134},{"id":"AKH-006","kind": ...` |

### Transitions

| Id | Name | Guard | Time | Priority | Code segment | Subpage |
|---|---|---|---|---|---|---|
| st-schedule | Flight Schedule |  |  |  |  | net-schedule |
| st-arrival | Approach, Landing & Taxi In |  |  |  |  | net-arrival |
| st-cabin | Turnaround: Cabin & PRM |  |  |  |  | net-cabin |
| st-ramp | Turnaround: Ramp, Fuel & Services |  |  |  |  | net-ramp |
| st-departure | Departure, Pushback & Take Off |  |  |  |  | net-departure |
| t-aght | Start Ground Handling (M8 · AGHT) |  |  |  | `// The turnaround splits into five concurrent threads: cabin, hold, fuel, // cabin service and departure planning. A counter token joins them again.` |  |
| t-thread-done | Thread Completed | `trd.id == tr.id` |  | P_HIGH |  |  |
| t-joined | All Handling Complete | `n == 0` |  | P_HIGH |  |  |

### Arcs

| Id | From | To | Inscription | Delay | Qualifier |
|---|---|---|---|---|---|
| e1 | Inbound Flights | Approach, Landing & Taxi In | `fl` |  |  |
| e2 | Flight Schedule | Inbound Flights | `fl` |  |  |
| e3 | Fleet Available | Flight Schedule | `ac` |  |  |
| e4 | Approach, Landing & Taxi In | Aircraft On Stand | `tr` |  |  |
| e5 | Aircraft On Stand | Start Ground Handling (M8 · AGHT) | `tr` |  | turnaround |
| e6 | Start Ground Handling (M8 · AGHT) | Cabin Thread | `tr` |  |  |
| e7 | Start Ground Handling (M8 · AGHT) | Catering Thread | `tr` |  |  |
| e8 | Start Ground Handling (M8 · AGHT) | Hold Thread | `tr` |  |  |
| e9 | Start Ground Handling (M8 · AGHT) | Fuel Thread | `tr` |  |  |
| e10 | Start Ground Handling (M8 · AGHT) | Cabin Service Thread | `tr` |  |  |
| e11 | Start Ground Handling (M8 · AGHT) | Departure Planning Thread | `tr` |  |  |
| e12 | Start Ground Handling (M8 · AGHT) | Turnaround Progress | `[tr, 6]` |  |  |
| e13 | Turnaround Progress | Thread Completed | `[tr, n]` |  |  |
| e14 | Thread Completed | Thread Completed | `trd` |  |  |
| e15 | Thread Completed | Turnaround Progress | `[tr, n - 1]` |  |  |
| e16 | Turnaround Progress | All Handling Complete | `[tr, n]` |  |  |
| e17 | All Handling Complete | Turnaround Complete | `tr` |  |  |
| e18 | Turnaround Complete | Departure, Pushback & Take Off | `tr` |  |  |
| e19 | Departure, Pushback & Take Off | Departed Flights | `fl` |  |  |
| e20 | Departure, Pushback & Take Off | Fleet Available | `ac` |  |  |
| e21 | Runways Available | Approach, Landing & Taxi In | `rw` |  |  |
| e22 | Approach, Landing & Taxi In | Runways Available | `rw` |  |  |
| e23 | Stands Available | Approach, Landing & Taxi In | `st` |  |  |
| e24 | Taxiway A Segments | Approach, Landing & Taxi In | `sg` |  |  |
| e25 | Approach, Landing & Taxi In | Taxiway A Segments | `sg` |  |  |
| e26 | Apron Entry Lanes (inbound) | Approach, Landing & Taxi In | `sg` |  |  |
| e27 | Approach, Landing & Taxi In | Apron Entry Lanes (inbound) | `sg` |  |  |
| e28 | Cabin Thread | Turnaround: Cabin & PRM | `tr` |  |  |
| e29 | Catering Thread | Turnaround: Cabin & PRM | `tr` |  |  |
| e30 | Turnaround: Cabin & PRM | Thread Completed | `tr` |  |  |
| e31 | Turnaround: Cabin & PRM | PRM in Terminal | `prm` |  |  |
| e32 | Hold Thread | Turnaround: Ramp, Fuel & Services | `tr` |  |  |
| e33 | Fuel Thread | Turnaround: Ramp, Fuel & Services | `tr` |  |  |
| e34 | Cabin Service Thread | Turnaround: Ramp, Fuel & Services | `tr` |  |  |
| e35 | Turnaround: Ramp, Fuel & Services | Thread Completed | `tr` |  |  |
| e36 | Container Pool | Turnaround: Ramp, Fuel & Services | `pool` |  |  |
| e37 | Turnaround: Ramp, Fuel & Services | Container Pool | `pool` |  |  |
| e38 | Departure Planning Thread | Departure, Pushback & Take Off | `tr` |  |  |
| e39 | Departure, Pushback & Take Off | Thread Completed | `tr` |  |  |
| e40 | Runways Available | Departure, Pushback & Take Off | `rw` |  |  |
| e41 | Departure, Pushback & Take Off | Runways Available | `rw` |  |  |
| e42 | Departure, Pushback & Take Off | Stands Available | `st` |  |  |
| e43 | Taxiway A Segments | Departure, Pushback & Take Off | `sg` |  |  |
| e44 | Departure, Pushback & Take Off | Taxiway A Segments | `sg` |  |  |
| e45 | Apron Exit Lanes (outbound) | Departure, Pushback & Take Off | `sg` |  |  |
| e46 | Departure, Pushback & Take Off | Apron Exit Lanes (outbound) | `sg` |  |  |

## Net: Flight Schedule

4 places, 1 transitions, 3 arcs.

### Places

| Id | Name | Colour set | Port | Initial marking |
|---|---|---|---|---|
| s-clock | Observed BER Arrival Demand | Flight |  | `[timed(#{"id":"ARR-BER-00001","callsign":"PGT65UP","airline":"Pegasus Airlines","carrierType":"low","direction":"ARR","schengen":false,"station":"UNKNOWN","pax":164,"prm":0,"sectorMin":120,"aircraft":#{"id":"ICAO24-4bb863","typeCode":"A20N","codeLetter":"C","body":"narrow","seats":180,"fuelCapL":267 ...` |
| s-seq | Unused legacy Counter | INT |  | `[]` |
| s-fleet | Fleet Available | Aircraft | in |  |
| s-out | Inbound Flights | Flight | out |  |

### Transitions

| Id | Name | Guard | Time | Priority | Code segment | Subpage |
|---|---|---|---|---|---|---|
| s-t-file | Release Observed Arrival Proxy | `fl.aircraft.id == ac.id` |  |  | `// Finite observed demand; aircraft identity is held until simulated departure. fl.aircraft = ac;` |  |

### Arcs

| Id | From | To | Inscription | Delay | Qualifier |
|---|---|---|---|---|---|
| e47 | Observed BER Arrival Demand | Release Observed Arrival Proxy | `fl` |  |  |
| e49 | Fleet Available | Release Observed Arrival Proxy | `ac` |  | aircraft |
| e52 | Release Observed Arrival Proxy | Inbound Flights | `fl` |  | flight |

## Net: Approach, Landing & Taxi In

14 places, 10 transitions, 28 arcs.

### Places

| Id | Name | Colour set | Port | Initial marking |
|---|---|---|---|---|
| a-in | Inbound Flights | Flight | in |  |
| a-rwy | Runways Available | Runway | io |  |
| a-stands | Stands Available | Stand | io |  |
| a-twy-main | Taxiway A Segments | TaxiSegment | io |  |
| a-twy-apron | Apron Entry Lanes (inbound) | TaxiSegment | io |  |
| a-out | Aircraft On Stand | Turnaround | out |  |
| a-enroute | En Route | Flight |  |  |
| a-tma | In TMA | Flight |  |  |
| a-planned | Stand Assigned | FlightStand |  |  |
| a-final | On Final Approach | TurnRunway |  |  |
| a-roll | Landing Roll | TurnRunway |  |  |
| a-vacated | Runway Vacated | Turnaround |  |  |
| a-taxi1 | Taxiing (Taxiway A) | TurnSeg |  |  |
| a-taxi2 | Taxiing (Apron) | TurnSeg |  |  |

### Transitions

| Id | Name | Guard | Time | Priority | Code segment | Subpage |
|---|---|---|---|---|---|---|
| a-t-dep-out | Arrival Input Transfer |  |  |  |  |  |
| a-t-tma | Arrival Queue Entry |  |  |  |  |  |
| a-t-stand-contact | Assign Contact Stand | `st.contact && stand_fits(st, fl.aircraft, fl.schengen)` |  |  |  |  |
| a-t-stand-remote | Assign Remote Stand | `!st.contact && stand_fits(st, fl.aircraft, fl.schengen)` |  |  |  |  |
| a-t-final | Acquire Arrival Runway | `runway_fits(rw, fl.aircraft)` |  |  | `// The turnaround object is created once the stand is known: from here on the // inbound leg, the outbound leg, the airframe and the stand travel together. let dep_lh = fl.aircraft.body == "wide" \|\| fl.aircraft.body == "superheavy"; let dep = fl; dep.id = "DEP-" + fl.studyCase; dep.direction = "DEP"; dep.callsign = fl.pairedCallsign; dep.station = fl.pairedDestination; let tr = #{ id: "TA-" + fl.id.sub_string(4), arr: fl, dep: dep, stand: st, upliftL: uplift_l(fl.aircraft.body, dep.sectorMin), hold: hold_kind(fl.aircraft.typeCode, fl.carrierType), nUlds: uld_count(hold_kind(fl.aircraft.typeCode, fl.carrierType), fl.aircraft.body, fl.pax), nDepUlds: uld_count(hold_kind(fl.aircraft.typeCode, fl.carrierType), fl.aircraft.body, dep.pax), // The boxes themselves are attached once they are actually worked, at unload. ulds: [], // Which optional services this rotation needs is decided once, here, so that the // guards downstream are deterministic: a die rolled separately in two mutually // exclusive guards can come up "no" in both and strand the token. needCater: if dep_lh \|\| fl.aircraft.body == "wide" \|\| fl.aircraft.body == "superheavy" { true } else if fl.carrierType == "full" { bernoulli(0.85) == 1 } else { bernoulli(0.35) == 1 }, needWater: if dep.sectorMin > 300 { true } else { bernoulli(0.55) == 1 } };` |  |
| a-t-land | Simulated Landing (proxy-fed) |  |  |  |  |  |
| a-t-vacate | Vacate Runway |  |  |  |  |  |
| a-t-twy-main | Enter Taxiway A |  |  |  |  |  |
| a-t-apron | Enter Apron |  |  |  |  |  |
| a-t-inblock | In-Block (M7 · AIBT) |  |  |  |  |  |

### Arcs

| Id | From | To | Inscription | Delay | Qualifier |
|---|---|---|---|---|---|
| e53 | Inbound Flights | Arrival Input Transfer | `fl` |  | flight |
| e54 | Arrival Input Transfer | En Route | `fl` |  |  |
| e55 | En Route | Arrival Queue Entry | `fl` |  | flight |
| e56 | Arrival Queue Entry | In TMA | `fl` |  |  |
| e57 | In TMA | Assign Contact Stand | `fl` |  | flight |
| e58 | Stands Available | Assign Contact Stand | `st` |  | stand |
| e59 | Assign Contact Stand | Stand Assigned | `[fl, st]` |  |  |
| e60 | In TMA | Assign Remote Stand | `fl` |  | flight |
| e61 | Stands Available | Assign Remote Stand | `st` |  | stand |
| e62 | Assign Remote Stand | Stand Assigned | `[fl, st]` |  |  |
| e63 | Stand Assigned | Acquire Arrival Runway | `[fl, st]` |  |  |
| e64 | Runways Available | Acquire Arrival Runway | `rw` |  | runway |
| e65 | Acquire Arrival Runway | On Final Approach | `[tr, rw]` |  |  |
| e66 | On Final Approach | Simulated Landing (proxy-fed) | `[tr, rw]` |  | turnaround |
| e67 | Simulated Landing (proxy-fed) | Landing Roll | `[tr, rw]` | `delay_sec(discrete(50, 85))` |  |
| e68 | Landing Roll | Vacate Runway | `[tr, rw]` |  | turnaround |
| e69 | Vacate Runway | Runways Available | `rw` |  |  |
| e70 | Vacate Runway | Runway Vacated | `tr` | `delay_sec((tr.stand.taxiIn.to_float() * 60.0 * 0.2 * (if rw.id == "RWY-13L" { 1.35 } else { 1.0 })).to_int())` |  |
| e71 | Runway Vacated | Enter Taxiway A | `tr` |  | turnaround |
| e72 | Taxiway A Segments | Enter Taxiway A | `sg` |  | taxiway |
| e73 | Enter Taxiway A | Taxiing (Taxiway A) | `[tr, sg]` | `delay_sec((tr.stand.taxiIn.to_float() * 60.0 * 0.45).to_int())` |  |
| e74 | Taxiing (Taxiway A) | Enter Apron | `[tr, sg]` |  | turnaround |
| e75 | Apron Entry Lanes (inbound) | Enter Apron | `sg2` |  | taxiway |
| e76 | Enter Apron | Taxiway A Segments | `sg` |  |  |
| e77 | Enter Apron | Taxiing (Apron) | `[tr, sg2]` | `delay_sec((tr.stand.taxiIn.to_float() * 60.0 * 0.35).to_int())` |  |
| e78 | Taxiing (Apron) | In-Block (M7 · AIBT) | `[tr, sg]` |  | turnaround |
| e79 | In-Block (M7 · AIBT) | Apron Entry Lanes (inbound) | `sg` |  |  |
| e80 | In-Block (M7 · AIBT) | Aircraft On Stand | `tr` | `delay_sec(discrete(45, 110))` |  |

## Net: Turnaround: Cabin & PRM

19 places, 18 transitions, 56 arcs.

### Places

| Id | Name | Colour set | Port | Initial marking |
|---|---|---|---|---|
| c-in | Cabin Thread | Turnaround | in |  |
| c-done | Thread Completed | Turnaround | out |  |
| c-prm-out | PRM in Terminal | PRMPax | out |  |
| c-cater-in | Catering Thread | Turnaround | in |  |
| c-buses | Apron Buses | Bus |  | `[{"id":"BUS-1","cap":80,"x":640,"y":400},{"id":"BUS-2","cap":80,"x":640,"y":400},{"id":"BUS-3","cap":80,"x":640,"y":400},{"id":"BUS-4","cap":80,"x":640,"y":400},{"id":"BUS-5","cap":80,"x":640,"y":400},{"id":"BUS-6","cap":80,"x":640,"y":400},{"id":"BUS-7","cap":80,"x":640,"y":400},{"id":"BUS-8","cap" ...` |
| c-ambu | Ambulifts | Ambulift |  | `[{"id":"AMB-1","x":640,"y":400},{"id":"AMB-2","x":640,"y":400},{"id":"AMB-3","x":640,"y":400},{"id":"AMB-4","x":640,"y":400}]` |
| c-agents | PRM Assistance Agents | PRMAgent |  | `[{"id":"PRA-1","x":640,"y":400},{"id":"PRA-2","x":640,"y":400},{"id":"PRA-3","x":640,"y":400},{"id":"PRA-4","x":640,"y":400},{"id":"PRA-5","x":640,"y":400},{"id":"PRA-6","x":640,"y":400},{"id":"PRA-7","x":640,"y":400},{"id":"PRA-8","x":640,"y":400}]` |
| c-clean | Cleaning Teams | CleaningTeam |  | `[{"id":"CLN-1","size":4,"x":640,"y":400},{"id":"CLN-2","size":4,"x":640,"y":400},{"id":"CLN-3","size":4,"x":640,"y":400},{"id":"CLN-4","size":4,"x":640,"y":400},{"id":"CLN-5","size":4,"x":640,"y":400},{"id":"CLN-6","size":4,"x":640,"y":400},{"id":"CLN-7","size":4,"x":640,"y":400},{"id":"CLN-8","size ...` |
| c-cater | Catering Trucks | CateringTruck |  | `[{"id":"CAT-1","x":640,"y":400},{"id":"CAT-2","x":640,"y":400},{"id":"CAT-3","x":640,"y":400},{"id":"CAT-4","x":640,"y":400},{"id":"CAT-5","x":640,"y":400},{"id":"CAT-6","x":640,"y":400}]` |
| c-deboarding | Deplaning (Airbridge) | Turnaround |  |  |
| c-deboarding-bus | Deplaning (Apron Bus) | TurnBus |  |  |
| c-prmq | PRM Deplaning Outstanding | TurnCount |  |  |
| c-cleanq | Awaiting Cleaning | Turnaround |  |  |
| c-cleaning | Cabin Cleaning in Progress | TurnCleaning |  |  |
| c-catering | Catering in Progress | TurnCatering |  |  |
| c-prmbq | PRM Boarding Outstanding | TurnCount |  |  |
| c-boarding | Boarding (Airbridge) | Turnaround |  |  |
| c-boarding-bus | Boarding (Apron Bus) | TurnBus |  |  |
| c-doorq | Awaiting Door Close | Turnaround |  |  |

### Transitions

| Id | Name | Guard | Time | Priority | Code segment | Subpage |
|---|---|---|---|---|---|---|
| c-t-deb-bridge | Deplaning Start (Airbridge) | `tr.stand.contact` |  |  |  |  |
| c-t-deb-bus | Deplaning Start (Apron Bus) | `!tr.stand.contact` |  |  |  |  |
| c-t-deb-bridge-end | Deplaning Complete |  |  |  |  |  |
| c-t-deb-bus-end | Deplaning Complete (Bus) |  |  |  |  |  |
| c-t-prm-deb-agent | PRM Deplaning (Agent) | `n > 0 && tr.stand.contact` |  |  | `let prm = #{ id: tr.arr.id + "-PRM" + n, flight: tr.arr.id, assist: pick_weighted([#{ w: 68, code: "WCHR" }, #{ w: 24, code: "WCHS" }, #{ w: 8, code: "WCHC" }]).code, phase: "arrival" };` |  |
| c-t-prm-deb-ambu | PRM Deplaning (Ambulift) | `n > 0 && !tr.stand.contact` |  |  | `let prm = #{ id: tr.arr.id + "-PRM" + n, flight: tr.arr.id, assist: pick_weighted([#{ w: 68, code: "WCHR" }, #{ w: 24, code: "WCHS" }, #{ w: 8, code: "WCHC" }]).code, phase: "arrival" };` |  |
| c-t-clean-start | Cabin Cleaning Start | `n == 0` |  |  |  |  |
| c-t-clean-end | Cabin Cleaning Complete |  |  |  |  |  |
| c-t-cater-start | Catering Start | `tr.needCater` |  |  |  |  |
| c-t-cater-skip | No Catering Uplift | `!tr.needCater` |  |  |  |  |
| c-t-cater-end | Catering Complete |  |  |  |  |  |
| c-t-prm-brd-agent | PRM Pre-Boarding (Agent) | `n > 0 && tr.stand.contact` |  |  | `let prm = #{ id: tr.dep.id + "-PRM" + n, flight: tr.dep.id, assist: pick_weighted([#{ w: 68, code: "WCHR" }, #{ w: 24, code: "WCHS" }, #{ w: 8, code: "WCHC" }]).code, phase: "departure" };` |  |
| c-t-prm-brd-ambu | PRM Pre-Boarding (Ambulift) | `n > 0 && !tr.stand.contact` |  |  | `let prm = #{ id: tr.dep.id + "-PRM" + n, flight: tr.dep.id, assist: pick_weighted([#{ w: 68, code: "WCHR" }, #{ w: 24, code: "WCHS" }, #{ w: 8, code: "WCHC" }]).code, phase: "departure" };` |  |
| c-t-board-bridge | Boarding Start (M11 · ASBT) | `n == 0 && tr.stand.contact` |  |  |  |  |
| c-t-board-bus | Boarding Start (M11 · ASBT, Bus) | `n == 0 && !tr.stand.contact` |  |  |  |  |
| c-t-board-bridge-end | Boarding Complete |  |  |  |  |  |
| c-t-board-bus-end | Boarding Complete (Bus) |  |  |  |  |  |
| c-t-doors | Doors Closed |  |  |  |  |  |

### Arcs

| Id | From | To | Inscription | Delay | Qualifier |
|---|---|---|---|---|---|
| e81 | Cabin Thread | Deplaning Start (Airbridge) | `tr` |  | turnaround |
| e82 | Deplaning Start (Airbridge) | Deplaning (Airbridge) | `tr` | `delay_sec(deboard_sec(tr.arr.aircraft.body, tr.arr.pax, true, tr.arr.carrierType))` |  |
| e83 | Cabin Thread | Deplaning Start (Apron Bus) | `tr` |  | turnaround |
| e84 | Apron Buses | Deplaning Start (Apron Bus) | `bus` |  |  |
| e85 | Deplaning Start (Apron Bus) | Deplaning (Apron Bus) | `[tr, bus]` | `delay_sec(drive_sec_between(bus.x, bus.y, tr.stand.x, tr.stand.y) + deboard_sec(tr.arr.aircraft.body, tr.arr.pax, false, tr.arr.carrierType) + bus_sec(tr.arr.pax, bus.cap))` |  |
| e86 | Deplaning (Airbridge) | Deplaning Complete | `tr` |  | turnaround |
| e87 | Deplaning Complete | PRM Deplaning Outstanding | `[tr, tr.arr.prm]` |  |  |
| e88 | Deplaning (Apron Bus) | Deplaning Complete (Bus) | `[tr, bus]` |  | turnaround |
| e89 | Deplaning Complete (Bus) | Apron Buses | `#{ id: bus.id, cap: bus.cap, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e90 | Deplaning Complete (Bus) | PRM Deplaning Outstanding | `[tr, tr.arr.prm]` |  |  |
| e91 | PRM Deplaning Outstanding | PRM Deplaning (Agent) | `[tr, n]` |  | turnaround |
| e92 | PRM Assistance Agents | PRM Deplaning (Agent) | `agt` |  |  |
| e93 | PRM Deplaning (Agent) | PRM Deplaning Outstanding | `[tr, n - 1]` | `delay_sec(prm_sec(true))` |  |
| e94 | PRM Deplaning (Agent) | PRM Assistance Agents | `#{ id: agt.id, x: tr.stand.x, y: tr.stand.y }` | `delay_sec(drive_sec_between(agt.x, agt.y, tr.stand.x, tr.stand.y) + prm_sec(true))` |  |
| e95 | PRM Deplaning (Agent) | PRM in Terminal | `prm` |  | assisted passenger |
| e96 | PRM Deplaning Outstanding | PRM Deplaning (Ambulift) | `[tr, n]` |  | turnaround |
| e97 | Ambulifts | PRM Deplaning (Ambulift) | `amb` |  |  |
| e98 | PRM Deplaning (Ambulift) | PRM Deplaning Outstanding | `[tr, n - 1]` | `delay_sec(drive_sec_between(amb.x, amb.y, tr.stand.x, tr.stand.y) + prm_sec(false))` |  |
| e99 | PRM Deplaning (Ambulift) | Ambulifts | `#{ id: amb.id, x: tr.stand.x, y: tr.stand.y }` | `delay_sec(drive_sec_between(amb.x, amb.y, tr.stand.x, tr.stand.y) + prm_sec(false))` |  |
| e100 | PRM Deplaning (Ambulift) | PRM in Terminal | `prm` |  | assisted passenger |
| e101 | PRM Deplaning Outstanding | Cabin Cleaning Start | `[tr, n]` |  | turnaround |
| e102 | Cleaning Teams | Cabin Cleaning Start | `cln` |  |  |
| e103 | Cabin Cleaning Start | Cabin Cleaning in Progress | `[tr, cln]` | `delay_sec(drive_sec_between(cln.x, cln.y, tr.stand.x, tr.stand.y) + (clean_sec(tr.arr.aircraft.body, tr.arr.carrierType).to_float() * 1.0).to_int())` |  |
| e104 | Cabin Cleaning in Progress | Cabin Cleaning Complete | `[tr, cln]` |  | turnaround |
| e105 | Cabin Cleaning Complete | Cleaning Teams | `#{ id: cln.id, size: cln.size, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e106 | Cabin Cleaning Complete | PRM Boarding Outstanding | `[tr, tr.dep.prm]` |  |  |
| e107 | Catering Thread | No Catering Uplift | `tr` |  |  |
| e108 | No Catering Uplift | Thread Completed | `tr` |  |  |
| e109 | Catering Thread | Catering Start | `tr` |  | turnaround |
| e110 | Catering Trucks | Catering Start | `cat` |  |  |
| e111 | Catering Start | Catering in Progress | `[tr, cat]` | `delay_sec(drive_sec_between(cat.x, cat.y, tr.stand.x, tr.stand.y) + cater_sec(tr.dep.aircraft.body, tr.dep.sectorMin, tr.dep.carrierType))` |  |
| e112 | Catering in Progress | Catering Complete | `[tr, cat]` |  | turnaround |
| e113 | Catering Complete | Catering Trucks | `#{ id: cat.id, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e114 | Catering Complete | Thread Completed | `tr` |  |  |
| e115 | PRM Boarding Outstanding | PRM Pre-Boarding (Agent) | `[tr, n]` |  | turnaround |
| e116 | PRM Assistance Agents | PRM Pre-Boarding (Agent) | `agt` |  |  |
| e117 | PRM Pre-Boarding (Agent) | PRM Boarding Outstanding | `[tr, n - 1]` | `delay_sec(prm_sec(true))` |  |
| e118 | PRM Pre-Boarding (Agent) | PRM Assistance Agents | `#{ id: agt.id, x: tr.stand.x, y: tr.stand.y }` | `delay_sec(drive_sec_between(agt.x, agt.y, tr.stand.x, tr.stand.y) + prm_sec(true))` |  |
| e119 | PRM Pre-Boarding (Agent) | PRM in Terminal | `prm` |  | assisted passenger |
| e120 | PRM Boarding Outstanding | PRM Pre-Boarding (Ambulift) | `[tr, n]` |  | turnaround |
| e121 | Ambulifts | PRM Pre-Boarding (Ambulift) | `amb` |  |  |
| e122 | PRM Pre-Boarding (Ambulift) | PRM Boarding Outstanding | `[tr, n - 1]` | `delay_sec(drive_sec_between(amb.x, amb.y, tr.stand.x, tr.stand.y) + prm_sec(false))` |  |
| e123 | PRM Pre-Boarding (Ambulift) | Ambulifts | `#{ id: amb.id, x: tr.stand.x, y: tr.stand.y }` | `delay_sec(drive_sec_between(amb.x, amb.y, tr.stand.x, tr.stand.y) + prm_sec(false))` |  |
| e124 | PRM Pre-Boarding (Ambulift) | PRM in Terminal | `prm` |  | assisted passenger |
| e125 | PRM Boarding Outstanding | Boarding Start (M11 · ASBT) | `[tr, n]` |  | turnaround |
| e126 | Boarding Start (M11 · ASBT) | Boarding (Airbridge) | `tr` | `delay_sec(board_sec(tr.dep.aircraft.body, tr.dep.pax, true, tr.dep.carrierType))` |  |
| e127 | PRM Boarding Outstanding | Boarding Start (M11 · ASBT, Bus) | `[tr, n]` |  | turnaround |
| e128 | Apron Buses | Boarding Start (M11 · ASBT, Bus) | `bus` |  |  |
| e129 | Boarding Start (M11 · ASBT, Bus) | Boarding (Apron Bus) | `[tr, bus]` | `delay_sec(drive_sec_between(bus.x, bus.y, tr.stand.x, tr.stand.y) + bus_sec(tr.dep.pax, bus.cap) + board_sec(tr.dep.aircraft.body, tr.dep.pax, false, tr.dep.carrierType))` |  |
| e130 | Boarding (Airbridge) | Boarding Complete | `tr` |  | turnaround |
| e131 | Boarding Complete | Awaiting Door Close | `tr` |  |  |
| e132 | Boarding (Apron Bus) | Boarding Complete (Bus) | `[tr, bus]` |  | turnaround |
| e133 | Boarding Complete (Bus) | Apron Buses | `#{ id: bus.id, cap: bus.cap, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e134 | Boarding Complete (Bus) | Awaiting Door Close | `tr` |  |  |
| e135 | Awaiting Door Close | Doors Closed | `tr` |  | turnaround |
| e136 | Doors Closed | Thread Completed | `tr` | `delay_sec(discrete(120, 260))` |  |

## Net: Turnaround: Ramp, Fuel & Services

17 places, 14 transitions, 45 arcs.

### Places

| Id | Name | Colour set | Port | Initial marking |
|---|---|---|---|---|
| r-hold-in | Hold Thread | Turnaround | in |  |
| r-fuel-in | Fuel Thread | Turnaround | in |  |
| r-svc-in | Cabin Service Thread | Turnaround | in |  |
| r-done | Thread Completed | Turnaround | out |  |
| r-uld-pool | Container Pool | ULDs | io |  |
| r-teams | Ramp Teams | RampTeam |  | `[{"id":"RMP-1","size":5,"x":640,"y":400},{"id":"RMP-2","size":5,"x":640,"y":400},{"id":"RMP-3","size":5,"x":640,"y":400},{"id":"RMP-4","size":5,"x":640,"y":400},{"id":"RMP-5","size":5,"x":640,"y":400},{"id":"RMP-6","size":5,"x":640,"y":400},{"id":"RMP-7","size":5,"x":640,"y":400},{"id":"RMP-8","size ...` |
| r-fuellers | Fuellers (hydrant / tanker) | Fueller |  | `[{"id":"HYD-1","kind":"hydrant","loadL":0,"rateLpm":2500,"tankL":0,"x":640,"y":400},{"id":"HYD-2","kind":"hydrant","loadL":0,"rateLpm":2500,"tankL":0,"x":640,"y":400},{"id":"HYD-3","kind":"hydrant","loadL":0,"rateLpm":2500,"tankL":0,"x":640,"y":400},{"id":"HYD-4","kind":"hydrant","loadL":0,"rateLpm" ...` |
| r-loaders | Belt & High Loaders | Loader |  | `[{"id":"BLT-1","kind":"belt","x":640,"y":400},{"id":"BLT-2","kind":"belt","x":640,"y":400},{"id":"BLT-3","kind":"belt","x":640,"y":400},{"id":"BLT-4","kind":"belt","x":640,"y":400},{"id":"BLT-5","kind":"belt","x":640,"y":400},{"id":"BLT-6","kind":"belt","x":640,"y":400},{"id":"BLT-7","kind":"belt"," ...` |
| r-service | Water & Lavatory Trucks | ServiceTruck |  | `[{"id":"SVC-1","x":640,"y":400},{"id":"SVC-2","x":640,"y":400},{"id":"SVC-3","x":640,"y":400},{"id":"SVC-4","x":640,"y":400},{"id":"SVC-5","x":640,"y":400},{"id":"SVC-6","x":640,"y":400},{"id":"SVC-7","x":640,"y":400},{"id":"SVC-8","x":640,"y":400}]` |
| r-unloading | Unloading in Progress | TurnRamp |  |  |
| r-loadq | Hold Emptied | Turnaround |  |  |
| r-loading | Loading in Progress | TurnRamp |  |  |
| r-driving | Fueller en Route | TurnFueller |  |  |
| r-fuelling | Refuelling in Progress | TurnFueller |  |  |
| r-watering | Potable Water in Progress | TurnService |  |  |
| r-lavq | Awaiting Lavatory Service | TurnService |  |  |
| r-lav | Lavatory Service in Progress | TurnService |  |  |

### Transitions

| Id | Name | Guard | Time | Priority | Code segment | Subpage |
|---|---|---|---|---|---|---|
| r-t-unload-start | Baggage Unload Start | `loader_fits(ldr.kind, tr.hold)` |  |  |  |  |
| r-t-unload-end | Baggage Unload Complete |  |  |  | `// The boxes that came out of the hold are real containers from the pool. let picked = pick_ulds(pool, tr.arr.aircraft.body, tr.nUlds); let tr2 = tr; tr2.ulds = picked;` |  |
| r-t-load-start | Baggage Load Start | `loader_fits(ldr.kind, tr.hold)` |  |  |  |  |
| r-t-load-end | Hold Closed |  |  |  | `// Outbound containers, again from the pool; the turnaround ends up carrying every // box it handled, inbound and outbound. let more = pick_ulds(pool, tr.dep.aircraft.body, tr.nDepUlds); let all = tr.ulds; for b in more { all.push(b); } let tr2 = tr; tr2.ulds = all;` |  |
| r-t-fuel-hyd | Connect Hydrant Dispenser | `tr.stand.hydrant && fu.kind == "hydrant"` |  |  |  |  |
| r-t-fuel-tnk | Dispatch Fuel Tanker | `!tr.stand.hydrant && fu.kind == "tanker" && fu.loadL >= tr.upliftL` |  |  |  |  |
| r-t-fuel-start | Refuelling Start |  |  |  |  |  |
| r-t-fuel-end | Refuelling Complete |  |  |  |  |  |
| r-t-tanker-refill | Tanker Reload at Depot | `fu.kind == "tanker" && fu.loadL < 22000` |  |  |  |  |
| r-t-water-start | Potable Water Start | `tr.needWater` |  |  |  |  |
| r-t-water-skip | No Cabin Service Required | `!tr.needWater` |  |  |  |  |
| r-t-water-end | Potable Water Complete |  |  |  |  |  |
| r-t-lav-start | Lavatory Service Start |  |  |  |  |  |
| r-t-lav-end | Lavatory Service Complete |  |  |  |  |  |

### Arcs

| Id | From | To | Inscription | Delay | Qualifier |
|---|---|---|---|---|---|
| e137 | Hold Thread | Baggage Unload Start | `tr` |  | turnaround |
| e138 | Ramp Teams | Baggage Unload Start | `rmp` |  |  |
| e139 | Belt & High Loaders | Baggage Unload Start | `ldr` |  |  |
| e140 | Baggage Unload Start | Unloading in Progress | `[tr, rmp, ldr]` | `delay_sec(drive_sec_between(ldr.x, ldr.y, tr.stand.x, tr.stand.y) + bag_sec(tr.hold, tr.arr.pax, tr.nUlds, false, tr.arr.aircraft.body, tr.arr.carrierType))` |  |
| e141 | Unloading in Progress | Baggage Unload Complete | `[tr, rmp, ldr]` |  | turnaround |
| e142 | Container Pool | Baggage Unload Complete | `pool` |  |  |
| e143 | Baggage Unload Complete | Container Pool | `pool` |  |  |
| e144 | Baggage Unload Complete | Ramp Teams | `#{ id: rmp.id, size: rmp.size, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e145 | Baggage Unload Complete | Belt & High Loaders | `#{ id: ldr.id, kind: ldr.kind, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e146 | Baggage Unload Complete | Hold Emptied | `tr2` |  |  |
| e147 | Hold Emptied | Baggage Load Start | `tr` |  | turnaround |
| e148 | Ramp Teams | Baggage Load Start | `rmp` |  |  |
| e149 | Belt & High Loaders | Baggage Load Start | `ldr` |  |  |
| e150 | Baggage Load Start | Loading in Progress | `[tr, rmp, ldr]` | `delay_sec(drive_sec_between(ldr.x, ldr.y, tr.stand.x, tr.stand.y) + bag_sec(tr.hold, tr.dep.pax, tr.nDepUlds, true, tr.dep.aircraft.body, tr.dep.carrierType))` |  |
| e151 | Loading in Progress | Hold Closed | `[tr, rmp, ldr]` |  | turnaround |
| e152 | Container Pool | Hold Closed | `pool` |  |  |
| e153 | Hold Closed | Container Pool | `pool` |  |  |
| e154 | Hold Closed | Ramp Teams | `#{ id: rmp.id, size: rmp.size, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e155 | Hold Closed | Belt & High Loaders | `#{ id: ldr.id, kind: ldr.kind, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e156 | Hold Closed | Thread Completed | `tr2` |  |  |
| e157 | Fuel Thread | Connect Hydrant Dispenser | `tr` |  | turnaround |
| e158 | Fuellers (hydrant / tanker) | Connect Hydrant Dispenser | `fu` |  |  |
| e159 | Connect Hydrant Dispenser | Fueller en Route | `[tr, fu]` | `delay_sec(drive_sec_between(fu.x, fu.y, tr.stand.x, tr.stand.y))` |  |
| e160 | Fuel Thread | Dispatch Fuel Tanker | `tr` |  | turnaround |
| e161 | Fuellers (hydrant / tanker) | Dispatch Fuel Tanker | `fu` |  |  |
| e162 | Dispatch Fuel Tanker | Fueller en Route | `[tr, fu]` | `delay_sec(drive_sec_between(fu.x, fu.y, tr.stand.x, tr.stand.y))` |  |
| e163 | Fueller en Route | Refuelling Start | `[tr, fu]` |  | turnaround |
| e164 | Refuelling Start | Refuelling in Progress | `[tr, fu]` | `delay_sec(fuel_sec(tr.upliftL, fu.rateLpm, tr.dep.aircraft.body, tr.dep.carrierType))` |  |
| e165 | Refuelling in Progress | Refuelling Complete | `[tr, fu]` |  | turnaround |
| e166 | Refuelling Complete | Fuellers (hydrant / tanker) | `#{ id: fu.id, kind: fu.kind, rateLpm: fu.rateLpm, tankL: fu.tankL, loadL: if fu.kind == "tanker" { fu.loadL - tr.upliftL } else { fu.loadL }, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e167 | Refuelling Complete | Thread Completed | `tr` |  |  |
| e168 | Fuellers (hydrant / tanker) | Tanker Reload at Depot | `fu` |  |  |
| e169 | Tanker Reload at Depot | Fuellers (hydrant / tanker) | `#{ id: fu.id, kind: fu.kind, rateLpm: fu.rateLpm, tankL: fu.tankL, loadL: fu.tankL, x: 1650, y: 400 }` | `delay_sec(drive_sec_between(fu.x, fu.y, 1650, 400) + ((fu.tankL - fu.loadL) / 2000) * 60 + 300)` |  |
| e170 | Cabin Service Thread | No Cabin Service Required | `tr` |  |  |
| e171 | No Cabin Service Required | Thread Completed | `tr` |  |  |
| e172 | Cabin Service Thread | Potable Water Start | `tr` |  | turnaround |
| e173 | Water & Lavatory Trucks | Potable Water Start | `svc` |  |  |
| e174 | Potable Water Start | Potable Water in Progress | `[tr, svc]` | `delay_sec(drive_sec_between(svc.x, svc.y, tr.stand.x, tr.stand.y) + discrete(420, 900))` |  |
| e175 | Potable Water in Progress | Potable Water Complete | `[tr, svc]` |  | turnaround |
| e176 | Potable Water Complete | Awaiting Lavatory Service | `[tr, svc]` |  |  |
| e177 | Awaiting Lavatory Service | Lavatory Service Start | `[tr, svc]` |  | turnaround |
| e178 | Lavatory Service Start | Lavatory Service in Progress | `[tr, svc]` | `delay_sec(discrete(480, 1020))` |  |
| e179 | Lavatory Service in Progress | Lavatory Service Complete | `[tr, svc]` |  | turnaround |
| e180 | Lavatory Service Complete | Water & Lavatory Trucks | `#{ id: svc.id, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e181 | Lavatory Service Complete | Thread Completed | `tr` |  |  |

## Net: Departure, Pushback & Take Off

23 places, 15 transitions, 42 arcs.

### Places

| Id | Name | Colour set | Port | Initial marking |
|---|---|---|---|---|
| d-plan-in | Departure Planning Thread | Turnaround | in |  |
| d-plan-out | Thread Completed | Turnaround | out |  |
| d-in | Turnaround Complete | Turnaround | in |  |
| d-stands | Stands Available | Stand | out |  |
| d-rwy | Runways Available | Runway | io |  |
| d-twy-main | Taxiway A Segments | TaxiSegment | io |  |
| d-twy-apron | Apron Exit Lanes (outbound) | TaxiSegment | io |  |
| d-out | Departed Flights | Flight | out |  |
| d-fleet | Fleet Available | Aircraft | out |  |
| d-tugs | Pushback Tugs | PushbackTug |  | `[{"id":"TUG-1","maxCode":"C","x":640,"y":400},{"id":"TUG-2","maxCode":"C","x":640,"y":400},{"id":"TUG-3","maxCode":"C","x":640,"y":400},{"id":"TUG-4","maxCode":"C","x":640,"y":400},{"id":"TUG-5","maxCode":"C","x":640,"y":400},{"id":"TUG-6","maxCode":"C","x":640,"y":400},{"id":"TUG-7","maxCode":"F"," ...` |
| d-deicers | De-icing Trucks | DeicingTruck |  | `[{"id":"DEI-1","fluidL":4000,"x":640,"y":400},{"id":"DEI-2","fluidL":4000,"x":640,"y":400},{"id":"DEI-3","fluidL":4000,"x":640,"y":400},{"id":"DEI-4","fluidL":4000,"x":640,"y":400}]` |
| d-tsatq | Planning in Progress | Turnaround |  |  |
| d-asrtq | Ready for Start-Up | Turnaround |  |  |
| d-tugged | Tug Attached | TurnTug |  |  |
| d-asatq | Start-Up Requested | TurnTug |  |  |
| d-pushq | Cleared for Pushback | TurnTug |  |  |
| d-pushing | Pushback in Progress | TurnTug |  |  |
| d-deiceq | Off Block | Turnaround |  |  |
| d-deicing | De-icing in Progress | TurnDeicer |  |  |
| d-taxiq | Ready to Taxi | Turnaround |  |  |
| d-taxi1 | Taxiing (Apron) | TurnSeg |  |  |
| d-taxi2 | Taxiing (Taxiway A) | TurnSeg |  |  |
| d-lineup | Lined Up | TurnRunway |  |  |

### Transitions

| Id | Name | Guard | Time | Priority | Code segment | Subpage |
|---|---|---|---|---|---|---|
| d-t-tobt | Departure Planning Start (assumed) |  |  |  |  |  |
| d-t-tsat | Departure Planning Complete (assumed) |  |  |  |  |  |
| d-t-ardt | Aircraft Ready (M12 · ARDT) |  |  |  |  |  |
| d-t-asrt | Start-Up Request (M13 · ASRT) |  |  |  |  |  |
| d-t-asat | Start-Up Approved (M14 · ASAT) |  |  |  |  |  |
| d-t-tug-attach | Pushback Tug Attached | `code_rank(tug.maxCode) >= code_rank(tr.arr.aircraft.codeLetter)` |  |  |  |  |
| d-t-push-start | Off Block (M15 · AOBT) |  |  |  |  |  |
| d-t-push-end | Pushback Complete |  |  |  |  |  |
| d-t-deice-start | De-icing Start | `needs_deicing(current_time())` |  |  |  |  |
| d-t-deice-end | De-icing Complete |  |  |  |  |  |
| d-t-deice-skip | No De-icing Required | `!needs_deicing(current_time())` |  |  |  |  |
| d-t-taxi-out | Taxi Out |  |  |  |  |  |
| d-t-taxi-main | Enter Taxiway A |  |  |  |  |  |
| d-t-lineup | Line Up | `runway_fits(rw, tr.arr.aircraft)` |  |  |  |  |
| d-t-takeoff | Take Off (M16 · ATOT) |  |  |  |  |  |

### Arcs

| Id | From | To | Inscription | Delay | Qualifier |
|---|---|---|---|---|---|
| e182 | Departure Planning Thread | Departure Planning Start (assumed) | `tr` |  | turnaround |
| e183 | Departure Planning Start (assumed) | Planning in Progress | `tr` | `delay_min(discrete(3, 9))` |  |
| e184 | Planning in Progress | Departure Planning Complete (assumed) | `tr` |  | turnaround |
| e185 | Departure Planning Complete (assumed) | Thread Completed | `tr` | `delay_min(discrete(2, 7))` |  |
| e186 | Turnaround Complete | Aircraft Ready (M12 · ARDT) | `tr` |  | turnaround |
| e187 | Aircraft Ready (M12 · ARDT) | Ready for Start-Up | `tr` | `sched_wait(tr.dep.stdMs)` |  |
| e188 | Tug Attached | Start-Up Request (M13 · ASRT) | `[tr, tug]` |  | turnaround |
| e189 | Start-Up Request (M13 · ASRT) | Start-Up Requested | `[tr, tug]` | `delay_sec(discrete(45, 150))` |  |
| e190 | Start-Up Requested | Start-Up Approved (M14 · ASAT) | `[tr, tug]` |  | turnaround |
| e191 | Start-Up Approved (M14 · ASAT) | Cleared for Pushback | `[tr, tug]` | `curfew_delay(delay_sec(discrete(30, 300)))` |  |
| e192 | Ready for Start-Up | Pushback Tug Attached | `tr` |  | turnaround |
| e193 | Pushback Tugs | Pushback Tug Attached | `tug` |  |  |
| e194 | Pushback Tug Attached | Tug Attached | `[tr, tug]` | `delay_sec(drive_sec_between(tug.x, tug.y, tr.stand.x, tr.stand.y))` |  |
| e195 | Cleared for Pushback | Off Block (M15 · AOBT) | `[tr, tug]` |  | turnaround |
| e196 | Off Block (M15 · AOBT) | Pushback in Progress | `[tr, tug]` | `delay_sec(discrete(180, 300))` |  |
| e197 | Pushback in Progress | Pushback Complete | `[tr, tug]` |  | turnaround |
| e198 | Pushback Complete | Pushback Tugs | `#{ id: tug.id, maxCode: tug.maxCode, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e199 | Pushback Complete | Stands Available | `tr.stand` |  | stand |
| e200 | Pushback Complete | Off Block | `tr` |  |  |
| e201 | Off Block | De-icing Start | `tr` |  | turnaround |
| e202 | De-icing Trucks | De-icing Start | `dei` |  |  |
| e203 | De-icing Start | De-icing in Progress | `[tr, dei]` | `delay_sec(drive_sec_between(dei.x, dei.y, tr.stand.x, tr.stand.y) + (if tr.arr.aircraft.body == "narrow" \|\| tr.arr.aircraft.body == "regional" { discrete(360, 720) } else { discrete(900, 1500) }))` |  |
| e204 | De-icing in Progress | De-icing Complete | `[tr, dei]` |  | turnaround |
| e205 | De-icing Complete | De-icing Trucks | `#{ id: dei.id, fluidL: dei.fluidL, x: tr.stand.x, y: tr.stand.y }` |  |  |
| e206 | De-icing Complete | Ready to Taxi | `tr` |  |  |
| e207 | Off Block | No De-icing Required | `tr` |  |  |
| e208 | No De-icing Required | Ready to Taxi | `tr` |  |  |
| e209 | Ready to Taxi | Taxi Out | `tr` |  | turnaround |
| e210 | Apron Exit Lanes (outbound) | Taxi Out | `sg` |  | taxiway |
| e211 | Taxi Out | Taxiing (Apron) | `[tr, sg]` | `delay_sec((tr.stand.taxiOut.to_float() * 60.0 * 0.35).to_int())` |  |
| e212 | Taxiing (Apron) | Enter Taxiway A | `[tr, sg]` |  | turnaround |
| e213 | Taxiway A Segments | Enter Taxiway A | `sg2` |  | taxiway |
| e214 | Enter Taxiway A | Apron Exit Lanes (outbound) | `sg` |  |  |
| e215 | Enter Taxiway A | Taxiing (Taxiway A) | `[tr, sg2]` | `delay_sec((tr.stand.taxiOut.to_float() * 60.0 * 0.65).to_int())` |  |
| e216 | Taxiing (Taxiway A) | Line Up | `[tr, sg]` |  | turnaround |
| e217 | Runways Available | Line Up | `rw` |  | runway |
| e218 | Line Up | Taxiway A Segments | `sg` |  |  |
| e219 | Line Up | Lined Up | `[tr, rw]` | `delay_sec(discrete(30, 100))` |  |
| e220 | Lined Up | Take Off (M16 · ATOT) | `[tr, rw]` |  | turnaround |
| e221 | Take Off (M16 · ATOT) | Runways Available | `rw` | `delay_sec(discrete(45, 80))` |  |
| e222 | Take Off (M16 · ATOT) | Departed Flights | `tr.dep` |  | flight |
| e223 | Take Off (M16 · ATOT) | Fleet Available | `tr.dep.aircraft` |  |  |

## Monitors (10)

| Name | Type | Enabled | Places | Transitions | Config |
|---|---|---|---|---|---|
| Turnaround time (AIBT → AOBT) | interval-duration | True |  | a-t-inblock, d-t-push-start | `{"startTransitionId": "a-t-inblock", "endTransitionId": "d-t-push-start", "correlationKey": "id"}` |
| Available stands (inherited capacity) | marking-size | True | p-stands |  | `{}` |
| Departures | transition-count | True |  | d-t-takeoff | `{}` |
| Aircraft waiting for fuel | marking-size | True | p-fuel-in |  | `{}` |
| Synthetic temperature (not BER observations) | data-collector | True |  |  | `{}` |
| De-icing operations | transition-count | True |  | d-t-deice-start | `{}` |
| Cleaning including vehicle travel | interval-duration | True |  | c-t-clean-start, c-t-clean-end | `{"startTransitionId": "c-t-clean-start", "endTransitionId": "c-t-clean-end", "correlationKey": "id"}` |
| Fuel service | interval-duration | True |  | r-t-fuel-start, r-t-fuel-end | `{"startTransitionId": "r-t-fuel-start", "endTransitionId": "r-t-fuel-end", "correlationKey": "id"}` |
| Boarding at bridge | interval-duration | True |  | c-t-board-bridge, c-t-board-bridge-end | `{"startTransitionId": "c-t-board-bridge", "endTransitionId": "c-t-board-bridge-end", "correlationKey": "id"}` |
| Boarding with bus access | interval-duration | True |  | c-t-board-bus, c-t-board-bus-end | `{"startTransitionId": "c-t-board-bus", "endTransitionId": "c-t-board-bus-end", "correlationKey": "id"}` |
