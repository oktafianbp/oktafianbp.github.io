/**
 * GET /api/vcard
 * Emits a privacy-safe RFC 6350 vCard (.vcf) contact card for HRD / Hiring Managers
 * without exposing personal mobile numbers or private civil IDs.
 */
export async function onRequestGet() {
  const lines = [
    "BEGIN:VCARD",
    "VERSION:3.0",
    "N:Prakosa;Oktafian Bayu;;S.T.;",
    "FN:Oktafian Bayu Prakosa, S.T.",
    "TITLE:OT-IT Systems Engineer (Power Protection, PLC/SCADA & Enterprise Software)",
    "EMAIL;TYPE=INTERNET;TYPE=PREF:ooktafian77@gmail.com",
    "ADR;TYPE=HOME:;;Madiun;East Java;;Indonesia",
    "URL:https://oktafianbp.github.io/",
    "URL:https://www.linkedin.com/in/oktafianbp/",
    "URL:https://github.com/oktafianbp",
    "NOTE:IABEE Washington Accord B.Eng. | ETS TOEFL ITP 590 (Listening C1) | PT PLN 20 kV PDKB & PT INKA (Persero) 15 kW SCADA & 394-test Laravel governance.",
    "REV:2026-12-07T06:00:00Z",
    "END:VCARD",
    "",
  ];
  return new Response(lines.join("\r\n"), {
    status: 200,
    headers: {
      "Content-Type": "text/vcard; charset=utf-8",
      "Content-Disposition": 'attachment; filename="Oktafian_Bayu_Prakosa_ST.vcf"',
      "Access-Control-Allow-Origin": "*",
      "Cross-Origin-Resource-Policy": "cross-origin",
      "Cache-Control": "public, max-age=3600",
    },
  });
}
