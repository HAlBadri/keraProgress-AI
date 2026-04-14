# DSGVO-Referenz für Gesundheits-Apps

**Zweck:** Referenz für die Codebase-Prüfung — Anforderungen an die Verarbeitung von Gesundheitsdaten und verwandten personenbezogenen Daten in medizinischen Software-Anwendungen (einschließlich DiGAV-Hinweisen).

**Herkunft / Qualitätshinweis:** Inhalt logisch aus dem Arbeitsdokument `dsgvo/DSGVO-Referenz für Gesundheits-Apps.docx` rekonstruiert. In der Word-Datei waren Tabellen und ein englischer MDR-/IEC-62304-Block teils **spaltenvermischt**; dieses Markdown stellt die **DSGVO-/DiGAV-Themen** wieder zusammenhängend dar. Für verbindliche Rechtsauslegung ist weiterhin der **Amtstext der DSGVO** und ggf. **Rechtsberatung** maßgeblich.

---

## 1. Gesundheitsdaten als besondere Kategorie (Art. 9 Abs. 1 DSGVO)

### 1.1 Grundsatz: Verarbeitungsverbot

Gesundheitsdaten zählen zu den **besonderen Kategorien** personenbezogener Daten gemäß **Art. 9 Abs. 1 DSGVO**. Ihre Verarbeitung ist **grundsätzlich untersagt**, sofern keine Ausnahme nach **Art. 9 Abs. 2 DSGVO** greift.

### 1.2 Definition „Gesundheitsdaten“ (Art. 4 Nr. 15 DSGVO)

Personenbezogene Daten, die sich auf die **körperliche oder geistige Gesundheit** einer natürlichen Person beziehen, einschließlich der Erbringung von Gesundheitsdienstleistungen, und aus denen Informationen über deren **Gesundheitszustand** hervorgehen.

### 1.3 Abgrenzung

Nicht **jede** Information im Gesundheitskontext ist automatisch Gesundheitsdatum im Sinne von Art. 9 — es kommt auf den **konkreten Informationsgehalt** an (z. B. reine Verwaltungsdaten ohne Bezug zum Gesundheitszustand können unter **Art. 6** ausreichen, sofern zutreffend).

### 1.4 Typische Zuordnung (Prüfhilfe)

| Datentyp (Beispiele) | Kategorie | Typische Rechtsgrundlage (Orientierung) |
|----------------------|-----------|------------------------------------------|
| Diagnosecodes, Befunde, Vitalparameter, Pentacam-/Bildgebungsmesswerte mit klinischem Bezug | Gesundheitsdaten (Art. 9) | Art. 9 Abs. 2 (z. B. Einwilligung lit. a, lit. h mit Bedingungen, etc.) — **jeweils mit juristischer Prüfung** |
| Name/E-Mail des Arztes, reine Terminverwaltung ohne Gesundheitsbezug | Personenbezogene Daten (Art. 6) | Art. 6 Abs. 1 (sofern erfüllt) |

---

## 2. Erlaubte Ausnahmen vom Verarbeitungsverbot (Art. 9 Abs. 2 DSGVO)

Die Verarbeitung von Gesundheitsdaten ist nur zulässig, wenn **eine der Ausnahmen** des Art. 9 Abs. 2 greift. Für Gesundheits-Apps ist u. a. relevant:

### 2.1 Ausdrückliche Einwilligung (Art. 9 Abs. 2 lit. a)

In der Praxis häufige Rechtsgrundlage für Gesundheits-Apps.

**Anforderungen an die Einwilligung (u. a. Art. 7 DSGVO):**

| Anforderung | Prüfkriterium im Code / Produkt |
|-------------|----------------------------------|
| Ausdrücklich | Separater Consent für Gesundheitsdaten; kein Zwang durch Pre-Ticking |
| Freiwillig | Nutzung der Kernfunktion ohne Gesundheitsdaten-Verarbeitung möglich, soweit angezeigt |
| Informiert | Vor Einwilligung vollständige, verständliche Information (Art. 13/14) |
| Zweckbindung | Pro Verarbeitungszweck separat dokumentiert und abfragbar |
| Widerruf | Jederzeit widerrufbar (Art. 7 Abs. 3); mindestens so einfach wie Erteilung |
| Nachweis | Zeitstempel / Protokoll der Einwilligung durch den Verantwortlichen nachweisbar |
| Minderjährige | Besondere Vorsicht; ggf. elterliche Einwilligung — **juristisch klären** |

### 2.2 Gesundheitsvorsorge und Behandlung (Art. 9 Abs. 2 lit. h)

Verarbeitung zulässig für Zwecke der Gesundheitsvorsorge, medizinischer Diagnostik, Versorgung oder Behandlung, sofern die Verarbeitung durch **Fachpersonal** oder unter dessen Verantwortung erfolgt und dem Beruflichen Geheimhaltungspflichtigen unterliegt (**Art. 9 Abs. 3 DSGVO** — nationale Berufsgeheimnisregelungen beachten).

**Prüfkriterien:** Medizinische Zweckbindung; Rollen- und Berechtigungskonzept; technische Absicherung der Schweigepflicht (Zugriffskontrollen).

### 2.3 Öffentliche Gesundheit / Medizinproduktesicherheit (Art. 9 Abs. 2 lit. i)

Verarbeitung aus Gründen des **öffentlichen Interesses** im Bereich der öffentlichen Gesundheit (u. a. hohe Qualitäts- und Sicherheitsstandards bei Gesundheitsversorgung, Arzneimitteln, **Medizinprodukten**). Stellt eine **Brücke zur EU-MDR** dar — dennoch **eigenständig** mit Art. 6/9 kombinieren und dokumentieren.

---

## 3. Allgemeine Datenschutzgrundsätze (Art. 5 Abs. 1 DSGVO)

Zusätzlich zu Art. 9 gelten die Grundsätze des Art. 5 Abs. 1:

| Grundsatz | Artikel | Anforderung (Kurz) | Prüfkriterium im Code |
|-----------|---------|-------------------|------------------------|
| Rechtmäßigkeit, Treu und Glauben, Transparenz | Art. 5 Abs. 1 lit. a | Rechtmäßige, faire, transparente Verarbeitung | Datenschutzerklärung, Rechtsgrundlagen dokumentiert |
| Zweckbindung | Art. 5 Abs. 1 lit. b | Nur für festgelegte, eindeutige Zwecke | Keine verdeckte Zweckänderung / Analytics |
| Datenminimierung | Art. 5 Abs. 1 lit. c | Nur erforderliche Daten | Keine überflüssigen Pflichtfelder |
| Richtigkeit | Art. 5 Abs. 1 lit. d | Sachlich richtig und aktuell | Korrekturmechanismen, Validierung |
| Speicherbegrenzung | Art. 5 Abs. 1 lit. e | Nur so lange wie nötig | Aufbewahrungsfristen, automatische Löschung |
| Integrität und Vertraulichkeit | Art. 5 Abs. 1 lit. f | Angemessene Sicherheit | Verschlüsselung, Zugriff, Logging |
| Rechenschaftspflicht | Art. 5 Abs. 2 | Nachweis der Einhaltung | Dokumentation, VVT, Audit-Trail |

---

## 4. Datenschutz-Folgenabschätzung — DSFA (Art. 35 DSGVO)

### 4.1 Wann verpflichtend?

Eine DSFA ist in der Regel bei Gesundheits-Apps **zu prüfen**, weil typischerweise mindestens eines der Kriterien des **Art. 35 Abs. 3** erfüllt ist, z. B.:

- Umfangreiche Verarbeitung besonderer Kategorien (**Gesundheitsdaten**) — **Art. 35 Abs. 3 lit. b**
- Systematische umfassende Bewertung persönlicher Aspekte — **Art. 35 Abs. 3 lit. a**
- Systematische Überwachung öffentlich zugänglicher großflächiger Bereiche — **Art. 35 Abs. 3 lit. c** (seltener bei reinen Apps)
- Einsatz neuer Technologien (z. B. KI/Cloud) — **Art. 35 Abs. 1** (Risikoorientierung)

### 4.2 Zeitpunkt

Die DSFA soll **vor Beginn** der Verarbeitung abgeschlossen sein (vor Go-Live).

### 4.3 Pflichtinhalte (Auszug)

Systematische Beschreibung der Vorgänge, Zwecke, Rechtsgrundlagen, Interessenabwägung, Notwendigkeit und Verhältnismäßigkeit, Risiken für Betroffene, geplante Abhilfemaßnahmen (TOMs).

### 4.4 Konsultation (Art. 36 DSGVO)

Wenn nach der DSFA ein **hohes Restrisiko** verbleibt, das nicht hinreichend gemindert werden kann, ist vor der Verarbeitung die **Aufsichtsbehörde** zu konsultieren.

---

## 5. Betroffenenrechte (Art. 15–22 DSGVO)

Jedes Recht muss in der Anwendung **technisch umsetzbar** sein, soweit anwendbar:

| Recht | Artikel | Kern |
|-------|---------|------|
| Auskunft | Art. 15 | Bestätigung, Kopie, Zwecke, Kategorien, Empfänger, Speicherdauer, Herkunft, automatisierte Entscheidungen |
| Berichtigung | Art. 16 | Unrichtige Daten berichtigen; unvollständige vervollständigen |
| Löschung („Recht auf Vergessenwerden“) | Art. 17 | u. a. Zweck entfallen, Widerruf Einwilligung, unrechtmäßige Verarbeitung — **Ausnahmen** (z. B. Aufbewahrungspflichten) beachten |
| Einschränkung | Art. 18 | u. a. bei Streit über Richtigkeit oder Rechtmäßigkeit |
| Datenübertragbarkeit | Art. 20 | Strukturiertes, maschinenlesbares Format, soweit technisch machbar |
| Widerspruch | Art. 21 | u. a. Direktwerbung — absolutes Widerspruchsrecht |
| Automatisierte Entscheidung | Art. 22 | Keine ausschließlich automatisierte Entscheidung mit Rechtswirkung/wesentlicher Beeinträchtigung — **Ausnahmen und Schutzmaßnahmen** beachten; bei Art. 9-Daten **verschärft** |

---

## 6. Datenschutz durch Technikgestaltung und —voreinstellungen (Art. 25 DSGVO)

### 6.1 Art. 25 Abs. 1 — Privacy by Design

Geeignete **technische und organisatorische Maßnahmen** (TOMs) bereits bei der **Festlegung der Mittel** und während der Verarbeitung.

**Prüfkriterien (Auszug):** Pseudonymisierung; Verschlüsselung at rest / in transit (TLS); Datenminimierung in der Architektur; Zugriffskontrollen (RBAC); Audit-Logging bei Zugriff auf Gesundheitsdaten.

### 6.2 Art. 25 Abs. 2 — Privacy by Default

Voreinstellungen so, dass **nur** für den jeweiligen Zweck **erforderliche** Daten verarbeitet werden: minimale Datenerhebung, minimale Zugänglichkeit, minimale Speicherdauer, **keine** Weitergabe an Dritte als Standard (**Opt-in** statt Opt-out für nicht notwendige Verarbeitungen).

---

## 7. Technische und organisatorische Maßnahmen — TOMs (Art. 32 DSGVO)

Der Verantwortliche und ggf. der Auftragsverarbeiter haben unter Berücksichtigung des **Stands der Technik**, der **Implementierungskosten**, der Art, des Umfangs, der Umstände und Zwecke der Verarbeitung sowie der **Eintrittswahrscheinlichkeit und Schwere** des Risikos **geeignete Maßnahmen** zu treffen.

**Art. 32 Abs. 1** (Auszug): (a) Pseudonymisierung und Verschlüsselung; (b) Vertraulichkeit, Integrität, Verfügbarkeit und Belastbarkeit; (c) Verfahren zur Wiederherstellung nach Zwischenfällen; (d) Verfahren zur regelmäßigen Überprüfung, Bewertung und Evaluierung.

**Prüfkriterien im Code:** Verschlüsselungsalgorithmen (keine veralteten Verfahren); Zugriffskontrollen; Rate-Limiting; Backups; Penetrationstests / Security-Scans in CI (organisatorisch).

---

## 8. Informationspflichten (Art. 13 und 14 DSGVO)

### 8.1 Direkterhebung (Art. 13)

Identität des Verantwortlichen, Kontakt **DSB** (falls benannt), Zwecke und **Rechtsgrundlage**, berechtigte Interessen (bei Art. 6 Abs. 1 lit. f), Empfänger, Drittlandübermittlung + Garantien, Speicherdauer, Betroffenenrechte, Widerruf bei Einwilligung, Beschwerderecht, Pflicht zur Bereitstellung (falls gesetzlich/vertraglich) und Folgen der Nichtbereitstellung, **automatisierte Entscheidungsfindung** inkl. Logik und Tragweite (falls zutreffend).

### 8.2 Dritterhebung (Art. 14)

Zusätzlich u. a.: Kategorien der Daten, **Quelle** der Daten, Frist für Information (u. a. innerhalb eines Monats oder bei erster Kommunikation).

**Prüfkriterium:** Vollständige, zum Zeitpunkt der Erhebung zugängliche Datenschutzerklärung.

---

## 9. Auftragsverarbeitung (Art. 28 DSGVO)

Bei Cloud, externen APIs, Analytics, Push-Diensten etc.: **schriftlicher Vertrag** nach **Art. 28 Abs. 3**, Weisungsgebundenheit, Nachweis angemessener TOMs beim Auftragsverarbeiter, Regelung zu **Unterauftragsverarbeitern**, Löschung/Rückgabe nach Ende des Auftrags.

---

## 10. Datenübermittlung in Drittländer (Art. 44–49 DSGVO)

| Mechanismus | Artikel (Orientierung) |
|---------------|-------------------------|
| Angemessenheitsbeschluss | Art. 45 |
| Geeignete Garantien (u. a. Standardvertragsklauseln) | Art. 46 |
| Binding Corporate Rules | Art. 47 |
| Ausnahmen (eng auszulegen) | Art. 49 |

**DiGAV (§ 4 Abs. 3 DiGAV):** Bei **Digitalen Gesundheitsanwendungen** verschärfte Anforderungen an Verarbeitung **außerhalb Deutschlands** — im Referenzdokument hervorgehoben; Details im **DiGAV-Text** prüfen.

**Prüfkriterien im Code:** Serverstandorte dokumentieren; jede Drittlandübermittlung (z. B. US-Cloud, LLM-API) mit Garantie abbilden.

---

## 11. Datenschutzbeauftragter — DSB (Art. 37 DSGVO)

Benennung u. a. wenn die Kerntätigkeit in **umfangreicher** Verarbeitung besonderer Kategorien (häufig bei Gesundheits-Apps) besteht. **Kontaktdaten** in der Datenschutzerklärung / App angeben.

---

## 12. Meldepflicht bei Datenschutzverletzungen (Art. 33–34 DSGVO)

### 12.1 Art. 33 — Aufsichtsbehörde

Unverzüglich, möglichst innerhalb von **72 Stunden** nach Bekanntwerden (sofern Risiko für Betroffene nicht unwahrscheinlich fernliegt). Inhalt: Art der Verletzung, Kategorien/Anzahl, Kontakt DSB, Folgen, Maßnahmen. **Dokumentation** aller Vorfälle.

### 12.2 Art. 34 — Betroffene

Bei **hohem Risiko** für Rechte und Freiheiten — sofern keine Ausnahmen (z. B. Verschlüsselung mit wirksamen Maßnahmen) greifen.

**Prüfkriterien (organisatorisch / technisch):** Incident-Response, ggf. Logging von Sicherheitsvorfällen.

---

## 13. Verzeichnis von Verarbeitungstätigkeiten — VVT (Art. 30 DSGVO)

Pflichtinhalt u. a.: Name/Kontakt Verantwortlicher, Zwecke, Kategorien Betroffener und Daten, Empfänger, Drittlandtransfers inkl. Garantien, Löschfristen, Beschreibung der TOMs.

**Prüfkriterium:** VVT im **Repository oder in der QMS-/Privacy-Dokumentation** versioniert vorhalten.

---

## 14. DiGAV-spezifische Anforderungen (Digitale Gesundheitsanwendungen)

Falls die Anwendung als **DiGA** eingestuft wird, gelten **zusätzliche** Anforderungen:

### 14.1 Datenschutz (§ 4 DiGAV)

- Einwilligung auf **bestimmte Zwecke** beschränkt — **§ 4 Abs. 2 DiGAV** (vier erlaubte Zweckkategorien im Gesetzestext prüfen).
- **§ 4 Abs. 3 DiGAV:** Verschärfte Anforderungen bei Datenverarbeitung **außerhalb Deutschlands**.

### 14.2 Datensicherheit (Anlage 1 DiGAV)

Anforderungen u. a. an Informationsmanagement, Schutzbedarfsanalyse, Verschlüsselung, **starke Authentisierung**, **rollenbasierte Autorisierung**, Protokollierung, Härtung, DoS-Schutz, Einhaltung branchenüblicher Standards (im Referenzdokument u. a. BSI TR-03161, OWASP Top 10, Penetrationstests genannt — jeweils **aktuellen DiGAV-/Anlagen-Text** zugrunde legen).

---

*Ende der DSGVO-/DiGAV-Referenz (Markdown-Ausgabe).*
