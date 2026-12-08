(function () {
  "use strict";
  var mount = document.getElementById("notfound-suggest");
  if (!mount) return;
  var path = (window.location.pathname || "").toLowerCase();
  var routes = [
    { rx: /(hmi|isa-101|control|alarm)/, title: "ISA-101 SCADA Control Room (/scada/)", href: "/scada/" },
    { rx: /(ladder|scl|rs485|studio|crc)/, title: "IEC 61131-3 PLC & Modbus Studio (/plc-studio/)", href: "/plc-studio/" },
    { rx: /(twin|isometric|pdkb|solar|paddy)/, title: "2.5D Isometric Digital Twins (/twin/)", href: "/twin/" },
    { rx: /(token|design|apca|sbom|symbol|foundry)/, title: "W3C DTCG Tokens & SBOM Foundry (/design-system/)", href: "/design-system/" },
    { rx: /(api|mcp|openapi|swagger|rpc|calc)/, title: "OpenAPI 3.1 & Remote MCP Console (/api-docs/)", href: "/api-docs/" },
    { rx: /(motor|scada|compressor|pm2230|inka)/, title: "15 kW Motor SCADA Case Study", href: "/projects/motor-scada/" },
    { rx: /(pln|20kv|pdkb|saidi|saifi|kartasura|grid)/, title: "PT PLN ULP Kartasura 20 kV PDKB Study", href: "/projects/pln-20kv-pdkb/" },
    { rx: /(kkn|solar|pv|jupamu|cingkrang|tepus|lifepo4)/, title: "KKN UII RTH Cingkrang 600 Wp Solar PV Study", href: "/projects/kkn-rth-cingkrang-solar/" },
    { rx: /(plc|s7|siemens|twincat|interlock)/, title: "Siemens S7-1200 & TwinCAT 3 Study", href: "/projects/s7-1200-plc-edge-iiot/" },
    { rx: /(cost|laravel|sha256|rbac|governance|audit)/, title: "Enterprise Cost Governance Study", href: "/projects/enterprise-cost-governance/" },
    { rx: /(lab|colab|wasm|sim|notebook|thesis|fire|hydro|park)/, title: "9 Engineering Colab & WASM Labs", href: "/labs/" },
    { rx: /(cv|resume|pdf|hire|contact|vcard|ics)/, title: "Download 2p ATS CVs & Contact", href: "/#dossier" },
    { rx: /(ask|bot|qa|question)/, title: "Ask Verified Dossier Agent [?]", href: "/?open=ask" },
    { rx: /(deck|slide|interview|scorecard)/, title: "Executive Screen-Share Deck [P]", href: "/?open=deck" }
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
