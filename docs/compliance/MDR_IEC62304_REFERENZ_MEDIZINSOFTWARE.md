# MDR / IEC 62304 / ISO 14971 — Referenz für Medizinsoftware (SaMD)

**Zweck:** Referenz für die Codebase-Prüfung — EU-MDR (Software als Medizinprodukt), IEC 62304 Software-Lebenszyklus, Anknüpfung an Risikomanagement (ISO 14971).

**Herkunft / Qualitätshinweis:** Inhalt aus dem englischsprachigen Block und den IEC-62304-Abschnitten des Arbeitsdokuments `dsgvo/DSGVO-Referenz für Gesundheits-Apps.docx` **logisch bereinigt** und mit der üblichen Gliederung von **MDR Annex VIII Rule 11** und **IEC 62304:2006+A1:2015** abgeglichen. Für verbindliche Konformität ist der **amtliche MDR-Text**, **harmonisierte Normen** und die **Klassifizierung durch die Benannte Stelle** maßgeblich.

---

## Teil A — EU MDR: Software als Medizinprodukt (SaMD)

### A.1 Qualifikation (Kontext)

Ob Software ein **Medizinprodukt** ist, richtet sich nach **Art. 2 MDR** und der **beabsichtigten medizinischen Zweckbestimmung** (u. a. MDCG 2019-11 — Leitlinie, nicht Rechtssatz).

### A.2 Rule 11 (Annex VIII MDR 2017/745) — Klassifizierung von Software

**Rule 11** ist die primäre Klassifizierungsregel für **eigenständige Software** mit medizinischer Zweckbestimmung (**SaMD**). Die Klasse hängt vom **Zweck** der Software und von den **Folgen eines Fehlers** (falsche Ausgabe) ab.

#### A.2.1 Risikoklassen (Orientierung)

| Klasse | Risikoniveau (Orientierung) | Beispiele (illustrativ) |
|--------|----------------------------|-------------------------|
| **Klasse I** | Niedrigstes Risiko | Software, die **keine** Informationen für Diagnose/Therapieentscheidungen liefert und **keine** vitalen Prozesse überwacht, sofern nicht anderweitig erfasst |
| **Klasse IIa** | Mittleres Risiko | Software, die Informationen für **Diagnose- oder Therapieentscheidungen** liefert (wenn nicht in höhere Klasse fallend) |
| **Klasse IIb** | Hohes Risiko | Software, bei der Fehlentscheidungen zu **schwerer Gesundheitsverschlechterung** oder **operativem Eingriff** führen können |
| **Klasse III** | Höchstes Risiko | Software, bei der Fehlentscheidungen **Tod** oder **irreversible Gesundheitsverschlechterung** verursachen können |

> **Hinweis:** Die **konkrete Klassenzuordnung** ist immer **einzelfallbezogen** anhand der Zweckbestimmung, der Anleitung für den Anwender und der klinischen Nutzung vorzunehmen.

#### A.2.2 Entscheidungslogik (vereinfachtes Schema)

1. Ist die Software dazu bestimmt, Informationen für **Diagnose- oder Therapeutische Entscheidungen** zu liefern?
   - **Nein** → Prüfen, ob **Überwachung vitaler physiologischer Prozesse** beabsichtigt ist (und ob Variationen **unmittelbare Gefahr** bedeuten können) — sonst ggf. niedrigere Klasse oder keine MP-Qualifikation.
   - **Ja** → Kann ein fehlerhaftes Ergebnis **Tod oder irreversible Verschlechterung** verursachen? → **Klasse III** in Betracht.
   - Wenn nicht: Kann es **schwere Verschlechterung oder chirurgischen Eingriff** verursachen? → **Klasse IIb** in Betracht.
   - Sonst oft **Klasse IIa** für klinisch relevante Entscheidungsunterstützung.

2. **Rule 3 / 3.5 (Annex VIII):** Software, die ein Gerät **steuert** oder dessen **Verwendung beeinflusst**, fällt in der Regel in die **gleiche Klasse wie das Gerät**. Wenn die Software **unabhängig** ist, wird sie **eigenständig** nach Rule 11 klassifiziert.

3. Wenn **mehrere Regeln** zutreffen, gilt die **strengste** (höhere Klasse).

#### A.2.3 Konsequenzen (Orientierung)

- Klinisch relevante SaMD, die **klinische Entscheidungen** informieren, landen häufig in **Klasse IIa oder höher** → Beteiligung einer **Benannten Stelle** (für IIa/IIb/III) und erhöhte Anforderungen an **technische Dokumentation**, **klinische Bewertung**, **PMS**, **Cybersicherheit**.
- **CE-Kennzeichnung** für alle Klassen, soweit Medizinprodukt vorliegt.
- **MDCG 2019-11** unterstützt Qualifikation und Klassifizierung — **Leitlinie**, kein Gesetzestext.

#### A.2.4 Typische Fehler (Pitfalls)

- Unpassende **Zweckbestimmung** → falsche Klassifizierung.
- Unzureichende **klinische Evidenz** für die MDR.
- **Cybersecurity** und **Lieferketten** (SOUP, Drittanbieter) nicht adressiert.
- Benannte Stelle / Audit-Kapazität nicht frühzeitig geplant.

---

## Teil B — IEC 62304: Software-Lebenszyklusprozesse

**IEC 62304** (*Medical device software — Software life cycle processes*) beschreibt **sichere** Entwicklung, Wartung und Außerbetriebnahme von **Medizinproduktsoftware**. Sie ist mit **ISO 14971** (Risikomanagement) und typischerweise **ISO 13485** (QMS) verzahnt.

### B.1 Anwendungsbereich (Auszug)

- Eigenständige SaMD (z. B. mobile Diagnose-/Therapieunterstützung).
- **SiMD** — Software **in** einem Gerät (z. B. Steuerung einer Insulinpumpe).
- Software für Diagnostik, Therapie oder Überwachung.

### B.2 Kernelemente des Lebenszyklus (Clauses — Kurzüberblick)

| Bereich | IEC 62304 (typisch) | Inhalt (Kurz) |
|---------|---------------------|----------------|
| Software-Entwicklung | **Clause 5** | Planung, Anforderungen, Architektur, Detaildesign, Implementierung, Integration, Systemtest, Freigabe |
| Software-Wartung | **Clause 6** | Wartungsplan, Problembewertung, Änderungen, Risiko in der Wartung, Freigabe von Updates |
| Risikomanagement | **Clause 7** | Verknüpfung mit ISO 14971 — Gefahren, Softwarebeitrag, Risikokontrollmaßnahmen, Verifikation der Wirksamkeit |
| Konfigurationsmanagement | **Clause 8** | Identifikation, Baselines, Änderungskontrolle, Versions-/Statusverfolgung, Audits, SOUP-Dokumentation |
| Problemlösung | **Clause 9** | Erfassung, Bewertung, Ursachenanalyse, Korrekturmaßnahmen, Verifikation/Regressionstests, Trendanalyse, Kommunikation |

### B.3 Software-Sicherheitsklassen (IEC 62304)

**Getrennt** von der MDR-Klasse, aber damit verwandt:

| Klasse | Schaden durch Softwarefehler (Orientierung) | Beispiel (illustrativ) |
|--------|-----------------------------------------------|-------------------------|
| **A** | Keine Verletzung oder Gesundheitsschaden möglich | einfache Anzeige nicht-diagnostischer Inhalte |
| **B** | Nicht schwerwiegender Verletzungsschaden möglich | z. B. einfache Überwachungs-Apps (je nach Risikoanalyse) |
| **C** | Tod oder schwerer Schaden möglich | z. B. geschlossene Regelkreise, kritische Steuerung |

**Prinzipien:** Klassifizierung **dokumentieren**, mit **ISO 14971** abstimmen; bei schwerem Schaden durch eine Komponente kann das **Gesamtsystem** Klasse C erfordern, sofern keine nachweisbaren **Risikokontrollen außerhalb** der Software den Schweregrad zuverlässig senken.

### B.4 Clause 5 — Software-Entwicklung (Auszug)

- **5.1 Software-Entwicklungsplanung** (A, B, C): Aktivitäten, Rollen, Lebenszyklusmodell, Werkzeuge, Kodierstandards, Integrations-/Verifikationsplan, Risikointegration, Dokumentationsanforderungen.
- **5.2 Software-Anforderungsanalyse** (A, B, C): Funktional, Performance, Schnittstellen, **Sicherheit**, Gebrauchstauglichkeit; aus Risikokontrollen ableitbar; **prüfbar** und **nachverfolgbar**.
- **5.3 Software-Architekturentwurf** (B, C): Zerlegung in Software-Items; **SOUP** identifizieren; Schnittstellen dokumentieren.
- **5.4 Software-Detailentwurf** (**nur C**): Logik, Datenflüsse, Schnittstellen auf Item-Ebene.
- **5.5 Implementierung und Unit-Verifikation** (Implementierung A/B/C; Unit-Verifikation **B und C**).
- **5.6 Integration und Integrationstests** (**B und C**).
- **5.7 Systemtests** (A, B, C): gegen Software-Anforderungsspezifikation; Risikokontrollen im System prüfen.
- **5.8 Freigabe** (A, B, C): Nachweis abgeschlossener Verifikation; bekannte Rest-Anomalien bewertet; Konfigurationsmanagement; Freigabedokumentation (für C strenger).

### B.5 Clause 6 — Wartung (Auszug)

Wartungsplan; Bewertung von Feedback/Problemen; Änderungen mit Risiko- und regulatorischer Wirkung; Verifikation von Modifikationen (Regression, besonders **C**); Konfigurationskontrolle; Kommunikation und Freigabe von Updates inkl. Nutzerdokumentation.

### B.6 Clause 7 — Risikomanagement (Auszug)

Kopplung an **ISO 14971**: Gefahren identifizieren, an denen Software beteiligt sein kann; Software-Sicherheitsklasse; Risikokontrollmaßnahmen in Software oder außerhalb; **Wirksamkeit** der Maßnahmen verifizieren; **Risikoakte** lebendig halten.

### B.7 Clause 8 — Konfigurationsmanagement (Auszug)

Konfigurationsobjekte (Quellcode, Anforderungen, Tests, Risikoakten); Baselines; Änderungsverfahren mit Bewertung und Freigabe; Audits; **SOUP** mit Version, bekannten Anomalien und Akzeptanz.

### B.8 Clause 9 — Problemlösung (Auszug)

Erfassung aus Tests, Nutzerfeedback, Reklamationen, PMS; Bewertung des Schadenpotenzials; Untersuchung und dokumentierte Ursachenanalyse (**B/C**); Korrekturmaßnahmen; Verifikation und Regression (**C**); Trendanalyse; Kommunikation an Kunden/Behörden bei Bedarf.

### B.9 Dokumentationsintensität nach Sicherheitsklasse (Prinzip)

Mit steigender Klasse **A → B → C** nehmen Pflichten zu **Architektur**, **Detaildesign**, **Unit-Verifikation**, **Integrations-/Regressionstests** und **Freigabenachweisen** zu.

---

## Teil C — ISO 14971 und MDR-Querschnitt (kurz)

- **ISO 14971:** Risikomanagement durch den **gesamten Lebenszyklus** — Gefahrenidentifikation, Risikobewertung, Risikokontrolle, Restrisiko, PMS-Feedback.
- **MDR Annex I** (Grundlegende Sicherheits- und Leistungsanforderungen): Für Software u. a. **§17** (IT/Security), **§18** (Elektrische/Mechanische — wo relevant), **§23** (Etikettierung/IFU) — **exakte Paragraphen im Amtsrecht prüfen**.

---

## Teil D — Klinische Bewertung & Marktüberwachung (Orientierung)

- **MDR Art. 61** (klinische Bewertung) und **Anhang XIV** — für Medizinprodukte je nach Klasse und Zweckbestimmung.
- **PMS / Vigilanz:** **Art. 83–85 MDR** (Marktüberwachung, Vigilanz) — Prozesse und meldepflichtige Vorkommnisse **organisatorisch** abbilden.

---

## Teil E — EU AI Act (Kontext für KI in Medizinsoftware)

Wenn die Software **KI/ML** nutzt, ist parallel die **Verordnung (EU) 2024/1689 (EU AI Act)** zu prüfen — insbesondere, ob ein **Hochrisiko-KI-System** (Anhang III u. a. medizinische Anwendungen) vorliegt. **Konkrete Pflichten** hängen von der **finalen Klassifizierung**, **Rollout** und **harmonisierten Normen** ab — **juristisch und produktbezogen** aktualisieren.

---

## Externe Quellen (im Original-Referenzdokument genannt)

Die folgenden Links wurden im Quelldokument als „Sources“ aufgeführt — **Inhalt und Verfügbarkeit** vor Nutzung verifizieren:

- `https://mdxcro.com/samd-compliance-guide-mdr-ai-act/`
- `https://www.securitycompass.com/blog/iec-62304-medical-software-lifecycle/`
- `https://revolve.healthcare/blog/rule-11-mdr`

---

*Ende der MDR-/IEC-62304-Referenz (Markdown-Ausgabe).*
