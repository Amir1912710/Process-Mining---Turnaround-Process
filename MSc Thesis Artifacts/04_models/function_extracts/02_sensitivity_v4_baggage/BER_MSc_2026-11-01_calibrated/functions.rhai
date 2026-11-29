// Functions declared in BER_MSc_2026-11-01_calibrated.ocpn
// SHA-256 of model file: 5e4f3b2d1e14d039a71a19a167601b195988ce60a4ec136b1b8417dc8ef0d08d
// 42 functions. Language: Rhai (executed by CPNsim).

// ---- dist_m ----
fn dist_m(x1, y1, x2, y2) {
    // Straight-line apron distance in metres. Service roads are not straight, so
    // callers apply a routing factor on top.
    let dx = x2.to_float() - x1.to_float();
    let dy = y2.to_float() - y1.to_float();
    (dx * dx + dy * dy).sqrt()
}

// ---- drive_min ----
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

// ---- drive_sec_between ----
fn drive_sec_between(x1, y1, x2, y2) {
    // Driving time in seconds, so it can be added to service durations before being
    // wrapped in a single delay_sec(...) on the arc.
    (drive_min(x1, y1, x2, y2) * 60.0).to_int()
}

// ---- code_rank ----
fn code_rank(c) {
    // ICAO aerodrome reference code letter as an ordinal, so stand/tug capability
    // can be compared against the aircraft that needs it.
    if c == "A" { 1 } else if c == "B" { 2 } else if c == "C" { 3 }
    else if c == "D" { 4 } else if c == "E" { 5 } else { 6 }
}

// ---- stand_fits ----
fn stand_fits(st, ac, schengen) {
    // Route/Schengen status is missing for many cases: do not fabricate a classification.
    // Study scenario disables border segregation; physical code compatibility remains.
    let sr = code_rank(st.maxCode);
    let ar = code_rank(ac.codeLetter);
    sr >= ar && sr <= ar + 1
}

// ---- runway_fits ----
fn runway_fits(rw, ac) {
    // Take-off run required: regional/narrow-bodies work off the shorter runway,
    // wide-bodies and the A380 need the long one.
    let need = if ac.body == "regional" { 1800 }
               else if ac.body == "narrow" { 2400 }
               else if ac.body == "wide" { 3000 }
               else { 3300 };
    rw.lengthM >= need
}

// ---- uplift_l ----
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

// ---- accept_lpm ----
fn accept_lpm(body) {
    // What the aircraft itself will take through its single-point refuelling coupling.
    // A narrow-body accepts far less than a hydrant dispenser can deliver, so on those
    // the aircraft is the bottleneck; on a wide-body the dispenser type starts to matter.
    if body == "regional" { 700 }
    else if body == "narrow" { 1100 }
    else if body == "wide" { 3000 }
    else { 4000 }
}

// ---- fuel_sec ----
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

// ---- deboard_sec ----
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

// ---- board_sec ----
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

// ---- bus_sec ----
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

// ---- prm_sec ----
fn prm_sec(contact) {
    // One assisted passenger. At a contact stand an agent with an aisle/transit chair
    // takes ~2 min; at a remote stand the ambulift has to be raised to the door sill
    // and lowered again, ~4 min per passenger.
    let per = if contact { 2.0 } else { 4.0 };
    (per * 60.0).to_int()
}

// ---- clean_sec ----
fn clean_sec(body, carrier_type) {
    if body == "narrow" {
        let m = if carrier_type == "low" { weibull(6.76, 2.16) } else { 5.0 + weibull(6.76, 2.16) };
        return (m * 60.0 * svc_scale(carrier_type)).to_int();
    }
    let base = if body == "regional" { 300 } else if body == "wide" { 1200 } else { 1800 };
    let spread = if carrier_type == "low" { discrete(60, 300) } else { discrete(420, 900) };
    base + spread
}

// ---- cater_sec ----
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

// ---- hold_kind ----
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

// ---- uld_count ----
fn uld_count(hold, body, pax) {
    // Bulk-loaded aircraft carry no containers at all: the unit of handling is the
    // individual bag, so there is nothing here to become a ULD object.
    if hold == "bulk" { return 0; }
    let base = if body == "wide" { 12 } else if body == "superheavy" { 22 } else { 3 };
    base + pax / 60
}

// ---- uld_fits ----
fn uld_fits(kind, body) {
    // A container's type belongs to the box. The A320 family only takes the
    // reduced-height LD3-45 (AKH); wide-bodies take full-height LD3 (AKE) and PMC pallets.
    if body == "wide" || body == "superheavy" { kind == "AKE" || kind == "PMC" }
    else { kind == "AKH" }
}

// ---- pick_ulds ----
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

// ---- loader_fits ----
fn loader_fits(loader_kind, hold) {
    // Loose bags come off a belt loader; containers need a high loader that lifts the
    // whole ULD to the sill. Neither can do the other's job.
    if hold == "bulk" { loader_kind == "belt" } else { loader_kind == "container" }
}

// ---- hold_sec ----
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

// ---- hash01 ----
fn hash01(n) {
    // Deterministic pseudo-random value in [0,1) from an integer. Weather has to be a
    // function of *time*, not a fresh draw per flight: otherwise two aircraft pushing
    // back a minute apart get their own private weather.
    let x = (n * 1103515245 + 12345) & 2147483647;
    x = (x ^ (x >> 16)) * 40503;
    x = x & 2147483647;
    (x % 100000).to_float() / 100000.0
}

// ---- smooth_noise ----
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

// ---- seasonal_mean_c ----
fn seasonal_mean_c(t) {
    // Monthly mean temperatures for a continental Central-European climate.
    // Index 0 is unused; month() returns 1-12.
    let means = [1.5, 0.2, 2.0, 6.5, 12.0, 17.0, 20.5, 22.5, 22.0, 17.0, 11.5, 5.5, 1.5];
    means[month(t)]
}

// ---- diurnal_c ----
fn diurnal_c(t) {
    // Daily cycle: coldest shortly before sunrise, warmest mid-afternoon. This is what
    // puts de-icing on the morning bank and leaves the afternoon departures alone.
    let h = hour_of_day(t).to_float() + minute_of_hour(t).to_float() / 60.0;
    4.2 * ((h - 15.0) * 0.2618).cos()
}

// ---- temp_anomaly_c ----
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

// ---- temp_c ----
fn temp_c(t) {
    // Observed BER 2 m temperature (Open-Meteo archive), hourly, starting 24 h before the epoch.
    let tc = [8.2,8.1,7.9,7.1,7.9,7.9,8.0,8.3,9.2,9.9,10.7,11.1,11.4,11.2,11.1,10.3,9.3,8.3,8.0,7.6,6.6,6.2,5.9,5.8,6.5,6.2,5.9,5.6,5.3,4.9,5.0,5.6,6.2,7.1,8.4,9.5,10.0,10.0,9.8,9.5,8.7,8.1,7.8,7.2,7.2,6.8,6.4,6.5,6.3,5.6,5.8,5.8,5.8,5.5,5.6,5.9,6.6,7.5,8.5,9.2,9.3,9.1,8.6,8.2,7.5,7.2,7.1,6.9,6.6,6.4,6.0,6.0,5.3,5.1,4.3,3.9,3.9,3.6,3.8,4.5,5.7,7.1,7.5,8.4,9.4,9.2,8.8,7.0,5.3,4.8,4.6,3.9,3.4,3.5,3.6,4.1,5.3,5.8,6.2,6.4,6.3,5.8,5.6,5.6,6.5,7.3,8.3,8.9,9.1,9.3,9.0,8.5,8.0,8.0,7.4,6.8,6.1,5.6,5.3,4.5,4.8,4.0,3.6,3.3,2.9,2.4,1.5,2.1,3.7,5.4,7.2,8.7,9.0,9.3,9.0,7.2,5.5,4.8,3.7,3.1,2.7,2.2,1.9,1.5];
    let i = t / 3600000 + 24;
    if i < 0 { i = 0; }
    if i >= tc.len() { i = tc.len() - 1; }
    tc[i]
}

// ---- precip_at ----
fn precip_at(t) {
    // Observed BER precipitation >= 0.1 mm/h or snowfall (Open-Meteo archive).
    let pw = [1,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0];
    let i = t / 3600000 + 24;
    if i < 0 { i = 0; }
    if i >= pw.len() { i = pw.len() - 1; }
    pw[i] == 1
}

// ---- needs_deicing ----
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

// ---- demand_weight ----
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

// ---- in_night_ban ----
fn in_night_ban(t) {
    // BER core night window, local time = UTC + 1 h (CET).
    hour_of_day(t + 3600000) < 5
}

// ---- curfew_delay ----
fn curfew_delay(base) {
    let due = current_time() + base;
    if !in_night_ban(due) { return base; }
    let loc = due + 3600000;
    let midnight_loc = loc - hour_of_day(loc) * 3600000 - minute_of_hour(loc) * 60000 - second_of_minute(loc) * 1000;
    // Reopen at 05:00 local, spread over the first 30 minutes.
    let open = midnight_loc + 5 * 3600000 + discrete(0, 1800) * 1000 - 3600000;
    open - current_time()
}

// ---- interarrival_sec ----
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

// ---- load_factor ----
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

// ---- pick_weighted ----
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

// ---- airlines ----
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

// ---- stations ----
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

// ---- airline_of ----
fn airline_of(name) {
    // The operator is a property of the airframe, so callsign and carrier type are
    // looked up from it rather than drawn again per leg.
    for a in airlines() { if a.name == name { return a; } }
    airlines()[0]
}

// ---- make_flight ----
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

// ---- sched_wait ----
fn sched_wait(std) {
    if std <= 0 { return 0; }
    let w = std - current_time();
    if w > 0 { w } else { 0 }
}

// ---- svc_scale ----
fn svc_scale(carrier_type) { if carrier_type == "low" { 1.3 } else { 1.0 } }

// ---- bag_sec ----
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
