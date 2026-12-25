(function () {
  "use strict";
  var mount = document.getElementById("notfound-suggest");
  if (!mount) return;
  var path = (window.location.pathname || "").toLowerCase();
  var legacyAliases = [
    { rx: /\/projects\/01[-_]/, href: "/projects/motor-scada/" },
    { rx: /\/projects\/02[-_]/, href: "/projects/pln-20kv-pdkb/" },
    { rx: /\/projects\/03[-_]/, href: "/projects/kkn-rth-cingkrang-solar/" },
    { rx: /\/projects\/04[-_]/, href: "/projects/enterprise-cost-governance/" },
    { rx: /\/projects\/05[-_]/, href: "/projects/s7-1200-plc-suite/" },
    { rx: /\/projects\/06[-_]/, href: "/projects/solar-paddy-telemetry/" },
    { rx: /\/projects\/07[-_]/, href: "/projects/forest-fire-ews/" },
    { rx: /\/projects\/08[-_]/, href: "/projects/hydroponic-telemetry/" },
    { rx: /\/projects\/09[-_]/, href: "/projects/smart-parking-telemetry/" },
  ];
  var aliasHit = legacyAliases.find(function (a) { return a.rx.test(path); });
  if (aliasHit && window.location && typeof window.location.replace === "function") {
    var prefix = path.indexOf("/id/") === 0 ? "/id" : "";
    window.location.replace(prefix + aliasHit.href);
    return;
  }
  var routes = [
    { rx: /(hmi|isa-101|control|alarm)/, title: "ISA-101 SCADA Control Room (/scada/)", href: "/scada/" },
    { rx: /(ladder|scl|rs485|studio|crc)/, title: "IEC 61131-3 PLC & Modbus Studio (/plc-studio/)", href: "/plc-studio/" },
    { rx: /(twin|isometric|pdkb|solar|paddy)/, title: "2.5D Isometric Digital Twins (/twin/)", href: "/twin/" },
    { rx: /(token|design|apca|sbom|symbol|foundry)/, title: "W3C DTCG Tokens & SBOM Foundry (/design-system/)", href: "/design-system/" },
    { rx: /(api|mcp|openapi|swagger|rpc|calc)/, title: "OpenAPI 3.1 & Remote MCP Console (/api-docs/)", href: "/api-docs/" },
    { rx: /(motor|scada|compressor|pm2230|inka)/, title: "15 kW Motor SCADA Case Study", href: "/projects/motor-scada/" },
    { rx: /(pln|20kv|pdkb|saidi|saifi|grid)/, title: "20 kV PDKB Distribution Reliability Study", href: "/projects/pln-20kv-pdkb/" },
    { rx: /(kkn|solar|pv|jupamu|cingkrang|tepus)/, title: "KKN UII RTH Cingkrang Solar LED Study", href: "/projects/kkn-rth-cingkrang-solar/" },
    { rx: /(plc|s7|siemens|twincat|interlock)/, title: "Siemens S7-1200 & TwinCAT 3 PLC Suite", href: "/projects/s7-1200-plc-suite/" },
    { rx: /(paddy|thesis|skripsi|sawah|fc28|tcs3200)/, title: "UII Solar 4G LTE Paddy Telemetry Thesis", href: "/projects/solar-paddy-telemetry/" },
    { rx: /(fire|ews|mq135|flame|kebakaran)/, title: "ESP32 Multi-Sensor Forest Fire Early Warning", href: "/projects/forest-fire-ews/" },
    { rx: /(hydro|hidroponik|hcsr04|ultrasonic)/, title: "ESP32 Hydroponic Reservoir Telemetry", href: "/projects/hydroponic-telemetry/" },
    { rx: /(park|parkir|tcrt5000|uart)/, title: "Dual-MCU Smart Parking Safety Monitor", href: "/projects/smart-parking-telemetry/" },
    { rx: /(cost|laravel|sha256|rbac|governance|audit)/, title: "Enterprise Cost Governance Study", href: "/projects/enterprise-cost-governance/" },
    { rx: /(lab|colab|wasm|sim|notebook|thesis|fire|hydro|park)/, title: "9 Engineering Colab & WASM Labs", href: "/labs/" },
    { rx: /(cv|resume|pdf|hire|contact|vcard|ics)/, title: "Download 2p ATS CVs & Contact", href: "/about/" },
    { rx: /(ask|bot|qa|question)/, title: "Ask Project Details & Availability", href: "/?open=ask" },
    { rx: /(scorecard|checklist|recruiter)/, title: "Recruiter Checklist & Summary", href: "/about/" }
  ];
  var match = routes.find(function (r) { return r.rx.test(path); });
  if (!match) return;
  var box = document.createElement("div");
  box.className = "notfound-match";
  var label = document.createElement("span");
  label.textContent = "Closest matching route for '" + path.slice(0, 48) + "': ";
  var link = document.createElement("a");
  link.className = "route-btn";
  link.href = match.href;
  var s1 = document.createElement("span"); s1.textContent = match.title;
  var s2 = document.createElement("span"); s2.textContent = match.href + " ->";
  link.appendChild(s1); link.appendChild(s2);
  box.appendChild(label); box.appendChild(link);
  mount.appendChild(box);
})();
