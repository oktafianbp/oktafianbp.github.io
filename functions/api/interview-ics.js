/**
 * GET /api/interview-ics?track=power|systems|hybrid&start=YYYYMMDDTHHMMSSZ
 * Generates a strict RFC 5545 .ics calendar invite with CRLF injection protection.
 */
const TRACK_MAP = {
  power: "Electrical, Power Protection & PLC/SCADA Interview",
  systems: "IIoT, Embedded & Enterprise Software Interview",
  risk: "Technology Risk, OT-IT Governance & Advisory Interview",
  hybrid: "OT-IT Systems Engineer Interview",
};

function cleanStamp(raw) {
  if (/^\d{8}T\d{6}Z$/.test(raw)) return raw;
  const d = new Date(Date.now() + 2 * 24 * 3600 * 1000);
  d.setUTCHours(3, 0, 0, 0); // 10:00 WIB (UTC+7)
  return d.toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
}

function addMinutes(stamp, mins) {
  const y = Number(stamp.slice(0, 4));
  const m = Number(stamp.slice(4, 6)) - 1;
  const day = Number(stamp.slice(6, 8));
  const hh = Number(stamp.slice(9, 11));
  const mm = Number(stamp.slice(11, 13));
  const ss = Number(stamp.slice(13, 15));
  const dt = new Date(Date.UTC(y, m, day, hh, mm + mins, ss));
  return dt.toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
}

export async function onRequestGet(context) {
  const url = new URL(context.request.url);
  const rawTrack = (url.searchParams.get("track") || "hybrid").toLowerCase().trim();
  const safeTrack = Object.prototype.hasOwnProperty.call(TRACK_MAP, rawTrack) ? rawTrack : "hybrid";
  const summaryBase = TRACK_MAP[safeTrack];
  const start = cleanStamp((url.searchParams.get("start") || "").trim());
  const end = addMinutes(start, 45);
  const nowStamp = new Date().toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
  const uid = `obp-${start}-${safeTrack}@oktafianbp.github.io`;

  const lines = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Oktafian Bayu Prakosa//Engineering Portfolio v21.4.0//EN",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    "BEGIN:VEVENT",
    `UID:${uid}`,
    `DTSTAMP:${nowStamp}`,
    `DTSTART:${start}`,
    `DTEND:${end}`,
    `SUMMARY:${summaryBase} - Oktafian Bayu Prakosa, S.T.`,
    "DESCRIPTION:Candidate: Oktafian Bayu Prakosa\\, S.T. (ooktafian77@gmail.com)\\nPortfolio: https://oktafianbp.github.io/\\nJSON Resume: https://oktafianbp.github.io/resume.json\\nColab Labs: https://oktafianbp.github.io/labs/",
    "LOCATION:Online Video Call (Add Google Meet / Microsoft Teams link)",
    "STATUS:TENTATIVE",
    "END:VEVENT",
    "END:VCALENDAR",
    "",
  ];

  return new Response(lines.join("\r\n"), {
    status: 200,
    headers: {
      "Content-Type": "text/calendar; charset=utf-8",
      "Content-Disposition": `attachment; filename="interview-oktafian-${safeTrack}.ics"`,
      "Access-Control-Allow-Origin": "*",
      "Cross-Origin-Resource-Policy": "cross-origin",
      "Cache-Control": "no-store",
    },
  });
}
