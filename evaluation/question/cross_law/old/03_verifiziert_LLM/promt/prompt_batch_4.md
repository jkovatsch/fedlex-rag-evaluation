# Verifikation Batch 4: Foerderung (EnFV + EnG + SuG + VwVG)

## Aufgabe
Du bist ein Schweizer Rechtsexperte. Prüfe kritisch, ob das RAG-System die **richtigen Gesetzesartikel** abgerufen hat.

Für jede Frage bewerte:
1. **Existenz**: Existiert der zitierte Artikel tatsächlich in diesem Gesetz? (Ja/Nein)
2. **Relevanz**: Ist der Artikel thematisch relevant für die Frage? (Ja/Teilweise/Nein)
3. **Vollständigkeit**: Fehlen wesentliche Artikel, die für eine korrekte Beantwortung nötig wären? Prüfe insbesondere die **Nachbarartikel** im selben Kapitel/Abschnitt — diese sind als Kontext mitgeliefert.
4. **Korrektheit der Wiedergabe**: Gibt der raw_output den Inhalt des Artikels korrekt wieder? (Ja/Teilweise/Nein — mit Begründung)

**Legende:**
- «⬅ ZITIERT» = Vom RAG-System abgerufener Artikel
- Alle anderen Artikel im selben Abschnitt dienen als Kontext zur Vollständigkeitsprüfung
- Bei grossen Abschnitten (>20 Art.) werden nur die Nachbarartikel (±3) gezeigt

Antworte pro Frage strukturiert. Sei kritisch — suche aktiv nach Fehlern.

---

## Gesetzestexte (Primärquellen)


### EnFV (SR 730.03)

#### 3. Kapitel: Allgemeine Bestimmungen zu den Projektierungsbeiträgen, zur Einmalvergütung und zu den Investitionsbeiträgen

**art_31**
Art. 31Ausschluss des Investitionsbeitrags1 Solange der Betreiber für eine Anlage eine Mehrkostenfinanzierung nach Artikel 73 Absatz 4 EnG, eine Einspeisevergütung oder eine gleitende Marktprämie erhält, kann ihm weder ein Projektierungsbeitrag noch eine Einmalvergütung noch ein Investitionsbeitrag zugesprochen werden.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	2 Hat ein Betreiber mit einem Teil seiner Photovoltaikanlage bereits am Einspeisevergütungssystem teilgenommen, so kann er für diesen Teil der Anlage keine Einmalvergütung beantragen.
		 Eingefügt durch Ziff. I der V vom 25. Nov. 2020 (AS 2020 6129). Fassung gemäss Ziff. I der V vom 29. Nov. 2023, in Kraft seit 1. Jan. 2024 (AS 2023 764).

**art_32**
Art. 32
		 Fassung gemäss Ziff. I der V vom 21. Mai 2025, in Kraft seit 1. Juli 2025 (AS 2025 383).
	Bewilligung des früheren BaubeginnsDie zuständige Behörde kann den früheren Baubeginn bei Wasserkraft-, Biomasse- und Geothermieanlagen bewilligen, wenn es mit schwerwiegenden Nachteilen verbunden wäre, die Zusicherung dem Grundsatz nach abzuwarten. Die Bewilligung gibt keinen Anspruch auf einen Investitionsbeitrag.

**art_33**
Art. 33
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	Anforderungen an den Betrieb und die Betriebstüchtigkeit der Anlage1 Eine Anlage, für die eine Einmalvergütung oder ein Investitionsbeitrag ausbezahlt wurde, muss ab der Inbetriebnahme der Anlage, der erheblichen Erweiterung oder der erheblichen Erneuerung während mindestens der folgenden Dauer so gewartet werden, dass ein regulärer Betrieb sichergestellt ist:a. 20 Jahre bei Photovoltaik-, Geothermie- und Windenergieanlagen;b. 15 Jahre bei KVA, Schlammverbrennungs- und Wasserkraftanlagen;c. 10 Jahre bei Biogasanlagen, Holzkraftwerken, Klärgas- und Deponiegasanlagen.2 Photovoltaikanlagen sind zudem während mindestens 20 Jahren so zu betreiben, dass eine Mindestproduktion, wie sie aufgrund des Standorts und der Ausrichtung zu erwarten ist, nicht unterschritten wird.3 Die Betreiber von Photovoltaikanlagen, für die eine Einmalvergütung gemäss Artikel 25 Absatz 3 EnG (hohe Einmalvergütung) gewährt wurde, dürfen während mindestens 20 Jahren ab der Inbetriebnahme der Anlage nicht vom Eigenverbrauch gemäss Artikel 16 EnG Gebrauch machen.

**art_34 ⬅ ZITIERT**
Art. 34Rückforderung der Projektierungsbeiträge, der Einmalvergütung und der Investitionsbeiträge
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	1 Für die Rückforderung der Projektierungsbeiträge, der Einmalvergütung und der Investitionsbeiträge sind die Artikel 28–30 des Subventionsgesetzes vom 5. Oktober 1990
		 SR 616.1
	 sinngemäss anwendbar.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	1bis Der Projektierungsbeitrag wird zurückgefordert, wenn eine neue Anlage oder die erhebliche Erweiterung einer Anlage trotz Erhalt einer Baubewilligung nicht realisiert wird.
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	2 Die Einmalvergütung oder der Investitionsbeitrag wird insbesondere ganz oder teilweise zurückgefordert, wenn die Anforderungen an den Betrieb und die Betriebstüchtigkeit nach Artikel 33 nicht oder nicht mehr erfüllt sind.3 Die Einmalvergütung oder der Investitionsbeitrag wird zudem ganz oder teilweise zurückgefordert, wenn die Bedingungen des Energiemarkts zu einer übermässigen Rentabilität führen.

**art_34_a**
Art. 34a
		 Eingefügt durch Ziff. I der V vom 23. Nov. 2022, in Kraft seit 1. Jan. 2023  (AS 2022 771).
	Rückforderung der Investitionsbeiträge für Prospektions- oder Erschliessungsprojekte von Geothermiereservoiren1 Wird ein Prospektions- oder Erschliessungsprojekt für ein Geothermiereservoir anderweitig genutzt und damit ein Gewinn erzielt, so kann das BFE die anteilsmässige oder vollständige Rückzahlung der ausbezahlten Investitionsbeiträge verfügen.2 Das BFE ist vor einer anderweitigen Nutzung oder einer Veräusserung zu informieren über:a. die geplante Art der Nutzung;b. die Eigentumsverhältnisse und die Trägerschaft;c. allfällige Gewinne und deren Umfang.

**art_35 ⬅ ZITIERT**
Art. 35
		 Fassung gemäss Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).
	KarenzfristWurde für die Erstellung einer neuen Photovoltaikanlage oder für die erhebliche Erweiterung einer Photovoltaikanlage eine hohe Einmalvergütung nach Anhang 2.1 Ziffer 2.10 gewährt, so kann frühestens ein Jahr nach Inbetriebnahme dieser Anlage oder Erweiterung eine weitere Photovoltaikanlage ohne Eigenverbrauch oder eine erhebliche Erweiterung einer solchen Anlage auf demselben Grundstück in Betrieb genommen werden und für diese eine hohe Einmalvergütung beantragt werden.

#### 3. Abschnitt: Gesuchsverfahren für kleine Photovoltaikanlagen

**art_41 ⬅ ZITIERT**
Art. 41Gesuch1 Das Gesuch um Einmalvergütung für kleine Photovoltaikanlagen ist nach Inbetriebnahme der Anlage bei der Vollzugsstelle einzureichen.2 Es hat sämtliche Angaben und Unterlagen gemäss Anhang 2.1 Ziffer 3 zu enthalten.3 Betreiber von Anlagen nach Artikel 7 Absatz 3 haben der Vollzugsstelle im Gesuch mitzuteilen, dass sie auf die Vergütung des Leistungsbeitrags (Anhang 2.1 Ziff. 2) für die Leistung ab 100 kW verzichten.4 Hat der Betreiber für dieselbe Anlage bereits ein Gesuch nach Artikel 21 oder 43 gestellt, so gilt dieses Gesuch mit dem Gesuch nach Absatz 1 als zurückgezogen.

**art_42**
Art. 42Festsetzung der EinmalvergütungErfüllt die Anlage die Anspruchsvoraussetzungen und stehen Mittel zur Berücksichtigung zur Verfügung, so setzt die Vollzugsstelle die Höhe der Einmalvergütung gestützt auf die Ansätze in Anhang 2.1 fest.

#### 4. Abschnitt: Gesuchsverfahren für grosse Photovoltaikanlagen

**art_43**
Art. 43Gesuch1 Das Gesuch um Einmalvergütung für grosse Photovoltaikanlagen ist bei der Vollzugsstelle einzureichen.2 Es hat sämtliche Angaben und Unterlagen nach Anhang 2.1 Ziffer 4.1 zu enthalten.3 Ändert sich nach Gesuchseinreichung die Kategorie oder die Leistung der projektierten Anlage, so hat die gesuchstellende Person dies der Vollzugsstelle umgehend mitzuteilen.

**art_44**
Art. 44
		 Fassung gemäss Ziff. I der V vom 25. Nov. 2020, in Kraft seit 1. Jan. 2021  (AS 2020 6129).
	Zusicherung dem Grundsatz nachSind die Anspruchsvoraussetzungen voraussichtlich erfüllt und stehen genügend Mittel zur Verfügung, so sichert die Vollzugsstelle die Einmalvergütung mit einer Verfügung dem Grundsatz nach zu.

**art_45 ⬅ ZITIERT**
Art. 45Inbetriebnahmefrist, Fristerstreckung und Meldepflichten
		 Fassung gemäss Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).
	1 Die Anlage ist spätestens in Betrieb zu nehmen:a. 12 Monate nach der Zusicherung nach Artikel 44;b. 6 Jahre nach der Zusicherung nach Artikel 44, wenn für die Erstellung der Anlage die raumplanerischen Grundlagen geändert werden müssen;c.
		 Eingefügt durch Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).
	 48 Monate nach der Zusicherung nach Artikel 44, wenn die Anlage nicht an ein Gebäude angebaut oder in ein Gebäude integriert wird.
		 Fassung gemäss Ziff. I der V vom 27. Febr. 2019, in Kraft seit 1. April 2019  (AS 2019 923).
	2 Die Inbetriebnahme ist der Vollzugsstelle spätestens drei Monate ab der Inbetriebnahme zu melden.3 Die Inbetriebnahmemeldung hat die Angaben und Unterlagen nach Anhang 2.1 Ziffer 4.2 zu enthalten.4 Kann die Frist für die Inbetriebnahme aus Gründen, für die der Antragsteller nicht einzustehen hat, nicht eingehalten werden, so kann die Vollzugsstelle diese auf Gesuch hin erstrecken. Das Gesuch ist vor Ablauf der Frist einzureichen.5 Bei Anlagen, für die der Winterstrombonus beantragt wird, ist der Vollzugsstelle nach dem ersten vollen Betriebsjahr eine detaillierte Baukostenabrechnung einzureichen.
		 Eingefügt durch Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).

**art_46 ⬅ ZITIERT**
Art. 46Entscheid1 Erfüllt die Anlage auch nach der Inbetriebnahme die Anspruchsvoraussetzungen, so setzt die Vollzugsstelle nach Erhalt der vollständigen Inbetriebnahmemeldung anhand der im Rahmen des Herkunftsnachweiswesens beglaubigten Anlagedaten die Höhe der Einmalvergütung fest.
		 Fassung gemäss Ziff. I der V vom 25. Nov. 2020, in Kraft seit 1. Jan. 2021  (AS 2020 6129).
	2 Hat eine gesuchstellende Person ihre Anlage, für die Mittel zur Verfügung stehen, in Betrieb genommen, bevor ihr die Einmalvergütung dem Grundsatz nach zugesichert wurde, so erlässt die Vollzugsstelle direkt eine Verfügung nach Absatz 1, wenn die betreffende Person die vollständige Inbetriebnahmemeldung eingereicht hat.3 Die Vollzugsstelle widerruft die Zusicherung nach Artikel 44 und weist das Gesuch um Einmalvergütung ab, wenn:a. die Anspruchsvoraussetzungen nicht erfüllt sind;b. die Inbetriebnahme nicht fristgerecht erfolgt;c. der Standort der Anlage nicht dem im Gesuch angegebenen entspricht.4 Sie kann die Zusicherung nach Artikel 44 auch widerrufen, wenn ihr die Inbetriebnahme nicht spätestens drei Monate ab der Inbetriebnahme gemeldet wird.

**art_46_a**
Art. 46a
		 Eingefügt durch Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).
	Berechnung des spezifischen Winterstromertrags und Auszahlung des Winterstrombonus1 Wurde die Baukostenabrechnung nach Artikel 45 Absatz 5 eingereicht, berechnet die Vollzugsstelle nach dem dritten vollen Winterhalbjahr den durchschnittlichen spezifischen Winterstromertrag.2 Die Vollzugsstelle berechnet gestützt auf den durchschnittlichen spezifischen Winterstromertrag den Winterstrombonus und zahlt diesen dem Betreiber aus.

#### 1. Abschnitt: Allgemeine Bestimmungen

**art_36 ⬅ ZITIERT**
Art. 36
		 Fassung gemäss Ziff. I der V vom 23. Nov. 2022, in Kraft seit 1. Jan. 2023  (AS 2022 771).
	Mindestgrösse für die Ausrichtung einer EinmalvergütungEine Einmalvergütung wird für Photovoltaikanlagen mit einer Leistung von mindestens 2 kW ausgerichtet.

**art_37**
Art. 37Erheblichkeit der Erweiterung oder Erneuerung einer AnlageDie Erweiterung oder Erneuerung einer Anlage ist erheblich, wenn die Leistung der Anlage durch die Erweiterung oder die Erneuerung um mindestens 2 kW gesteigert wird.

**art_38 ⬅ ZITIERT**
Art. 38Berechnung der Einmalvergütung und Ansätze 
		 Fassung gemäss Ziff. I der V vom 23. Nov. 2022, in Kraft seit 1. Jan. 2023  (AS 2022 771).
	1 Die Einmalvergütung setzt sich aus einem Grund- und einem Leistungsbeitrag zusammen.1bis Der Leistungsbeitrag wird um einen oder mehrere Boni erhöht, wenn die Voraussetzungen nach Artikel 30c Absatz 2 erfüllt sind.
		 Eingefügt durch Ziff. I der V vom 24. Nov. 2021 (AS 2021 820). Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025 (AS 2024 708).
	1ter Erfüllen nur Teile einer Anlage die Voraussetzungen für einen Bonus, so werden die Boni nur für die Leistung dieser Teile gewährt.
		 Eingefügt durch Ziff. I der V vom 23. Nov. 2022 (AS 2022 771). Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025 (AS 2024 708).
	1quater Für Anlagen, die einen Winterstrombonus erhalten, besteht kein Anspruch auf den Neigungswinkelbonus.
		 Eingefügt durch Ziff. I der V vom 23. Nov. 2022 (AS 2022 771). Fassung gemäss Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026 (AS 2025 830).
	1quinquies Der Winterstrombonus wird erst nach dem dritten vollen Winterhalbjahr gewährt. Sind die Anspruchsvoraussetzungen für den Winterstrombonus zu diesem Zeitpunkt nicht erfüllt oder verzichtet der Betreiber bis spätestens einen Monat nach Erhalt der Mitteilung, dass die Anspruchsvoraussetzungen erfüllt sind, auf den Winterstrombonus, kann ein allfälliger Anspruch auf einen Neigungswinkelbonus geltend gemacht werden.
		 Eingefügt durch Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).
	2 Die Ansätze sind im Anhang 2.1 festgelegt. Das Eidgenössische Departement für Umwelt, Verkehr, Energie und Kommunikation (UVEK) überprüft sie jährlich. Bei einer wesentlichen Veränderung der Verhältnisse stellt es dem Bundesrat Antrag auf deren Anpassung.3 Für grosse Photovoltaikanlagen, die ab dem 1. Januar 2013 und bis zum 31. März 2025 in Betrieb genommen wurden, gelten die Ansätze für die angebauten und freistehenden Anlagen, auch wenn sie der Kategorie der integrierten Anlagen angehören.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	4 Für erhebliche Erweiterungen oder Erneuerungen wird nur ein Leistungsbeitrag im Umfang der Leistungssteigerung entrichtet, die mit der Erweiterung oder Erneuerung erreicht wird. Es wird kein Grundbeitrag entrichtet.5 Wird eine Anlage bereits vor Erhalt der Einmalvergütung erweitert, so werden der Grundbeitrag für den zuerst in Betrieb genommenen Anlagenteil und der Leistungsbeitrag entsprechend dem Inbetriebnahmedatum der einzelnen Anlagenteile ausbezahlt.6 Besteht eine Anlage aus mehreren Modulfeldern, die verschiedenen Kategorien nach Artikel 6 angehören, so berechnet sich der Grundbeitrag nach dem nach Leistung gewichteten Mittelwert der Ansätze und der Leistungsbeitrag entsprechend den Anteilen der Leistung pro Kategorie.

**art_38_a**
Art. 38a
		 Eingefügt durch Ziff. I der V vom 23. Nov. 2022, in Kraft seit 1. Jan. 2023  (AS 2022 771).
	Festsetzung der Einmalvergütung durch Auktionen1 Für Projekte zur Erstellung neuer Photovoltaikanlagen ohne Eigenverbrauch ab einer Leistung von 150 kW wird die Höhe der Einmalvergütung durch Auktionen bestimmt.2 Für Photovoltaikanlagen, die ausserhalb von Bauzonen erstellt werden sollen und die gewisse zusätzliche Kriterien erfüllen, können separate Spezialauktionen durchgeführt werden.3 Die mittels Auktionen bestimmte Einmalvergütung besteht aus einem Leistungsbeitrag pro Kilowatt installierte Leistung.4 Der Ansatz, der im Gebot angegeben wurde, wird um einen oder mehrere Boni erhöht, wenn die Voraussetzungen nach Artikel 30c Absatz 2 erfüllt sind.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	4bis Für Anlagen, die einen Winterstrombonus erhalten, besteht kein Anspruch auf den Neigungswinkelbonus.
		 Eingefügt durch Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).
	5 Die Höhe der Boni ist in Anhang 2.1 Ziffer 2.7 festgelegt.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).
	5bis Der Winterstrombonus wird erst nach dem dritten vollen Winterhalbjahr gewährt. Sind die Anspruchsvoraussetzungen für den Winterstrombonus zu diesem Zeitpunkt nicht erfüllt oder verzichtet der Betreiber bis spätestens einen Monat nach Erhalt der Mitteilung, dass die Anspruchsvoraussetzungen erfüllt sind, auf den Winterstrombonus, kann ein allfälliger Anspruch auf einen Neigungswinkelbonus geltend gemacht werden.
		 Eingefügt durch Ziff. I der V vom 26. Nov. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 830).
	6 Erfüllen nur Teile einer Anlage die Voraussetzungen für einen Bonus, so werden die Boni nur für die Leistung dieser Teile gewährt.
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 708).

**art_38_b**
Art. 38b
		 Eingefügt durch Ziff. I der V vom 17. März 2023, in Kraft seit 1. April 2023  (AS 2023 144).
	Grundsatz für die Festsetzung der Einmalvergütung für Anlagen nach Artikel 71a EnGDie Einmalvergütung für Anlagen nach Artikel 71a Absatz 2 EnG entspricht den ungedeckten Kosten, maximal aber 60 Prozent der anrechenbaren Investitionskosten.


### EnG (SR 730.0)

#### 5. Kapitel: Investitionsbeitrag für Photovoltaik-, Wasserkraft-, Biomasse-, Windenergie- und Geothermieanlagen

**art_24**
Art. 24
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	Grundsätze1 Für Anlagen zur Erzeugung von Elektrizität aus erneuerbaren Energien kann, soweit die Mittel reichen (Art. 35 und 36), gestützt auf die Bestimmungen dieses Kapitels ein Investitionsbeitrag in Anspruch genommen werden.2 Beiträge nach den Artikeln 26 Absatz 3bis, 27a Absatz 3 und 27b Absatz 3 können in Anspruch genommen werden für Projektierungsleistungen, die ab dem 3. April 2020 vorgenommen werden.
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).

**art_25 ⬅ ZITIERT**
Art. 25
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	Investitionsbeitrag für Photovoltaikanlagen1 Für die Erstellung neuer Photovoltaikanlagen und die erhebliche Erweiterung von Photovoltaikanlagen kann ein Investitionsbeitrag (Einmalvergütung) in Anspruch genommen werden.2 Die Einmalvergütung beträgt höchstens 30 Prozent der bei der Inbetriebnahmemassgeblichen Investitionskosten von Referenzanlagen.3 Für Anlagen, die die gesamte produzierte Elektrizität einspeisen, kann die Einmalvergütung in Abweichung von Absatz 2 bis zu 60 Prozent der bei der Inbetriebnahme massgeblichen Investitionskosten von Referenzanlagen betragen.

**art_25_a**
Art. 25a
		 Eingefügt durch Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	Auktionen für die Einmalvergütung1 Für die Erstellung neuer Photovoltaikanlagen ohne Eigenverbrauch ab einer Leistung von 150 kW kann der Bundesrat vorsehen, dass die Höhe der Einmalvergütung durch Auktionen bestimmt wird. Sie darf die Investitionsbeiträge nach Artikel 25 nicht übersteigen.2 Der Vergütungssatz pro Kilowatt Leistung ist das Hauptkriterium für den Zuschlag. Der Bundesrat kann weitere Kriterien vorsehen.3 Der Bundesrat kann vorsehen, dass eine Sicherheitsleistung von bis zu 10 Prozent dessen zu hinterlegen ist, was die Einmalvergütung für die gesamte gebotene Leistung betragen würde, und deren Verwendung regeln.4 Er kann Sanktionen von bis zu 10 Prozent dessen vorsehen, was die Einmalvergütung für die gesamte gebotene Leistung betragen würde, insbesondere für den Fall, dass ein Projekt:a. nicht innerhalb der gesetzten Frist realisiert wird;b. die im Angebot, für das die Auktionsteilnehmerin oder der Auktionsteilnehmer den Zuschlag erhalten hat, zugesicherten Ziele nicht oder nur teilweise erreicht;c. die im Angebot, für das die Auktionsteilnehmerin oder der Auktionsteilnehmer den Zuschlag erhalten hat, zugesicherten Eigenschaften nicht oder nur teilweise aufweist.

**art_26**
Art. 26
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	Investitionsbeitrag für Wasserkraftanlagen1 Ein Investitionsbeitrag kann in Anspruch genommen werden für:a. die Erstellung neuer Wasserkraftanlagen mit einer Leistung von mindestens 1 MW;b. erhebliche Erweiterungen von Anlagen, die nach der Erweiterung eine Leistung von mindestens 300 kW aufweisen;c. erhebliche Erneuerungen von Anlagen, die nach der Erneuerung eine Leistung von mindestens 300 kW aufweisen.2 Kein Anspruch auf einen Investitionsbeitrag besteht für den Anteil der Anlage, der dem Umwälzbetrieb dient. Der Bundesrat kann Ausnahmen vorsehen, wenn ein ausgewiesener Bedarf an zusätzlichen Speicherkapazitäten besteht, um erneuerbare Energien integrieren zu können.3 Der Investitionsbeitrag beträgt:a. höchstens 60 Prozent der anrechenbaren Investitionskosten: für Anlagen nach Absatz 1 Buchstaben a und b;b. höchstens 40 Prozent der anrechenbaren Investitionskosten: für Anlagen nach Absatz 1 Buchstabe c.3bis Für die Projektierung neuer Wasserkraftanlagen oder erheblicher Erweiterungen von Wasserkraftanlagen kann ein Beitrag in Anspruch genommen werden, wenn die Anforderungen nach Absatz 1 Buchstaben a und b erfüllt sind. Er beträgt höchstens 40 Prozent der anrechenbaren Projektierungskosten und wird von einem allfälligen Investitionsbeitrag nach Absatz 1 in Abzug gebracht.
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	4 Die Leistungsuntergrenzen nach Absatz 1 gelten nicht für Nebennutzungsanlagen.5 Der Bundesrat kann weitere Wasserkraftanlagen von den Leistungsuntergrenzen nach Absatz 1 ausnehmen, sofern sie:a. innerhalb von bereits genutzten Gewässerstrecken liegen; oderb. mit keinen neuen Eingriffen in natürliche oder ökologisch wertvolle Gewässer verbunden sind.

**art_27**
Art. 27
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	Investitionsbeitrag für Biomasseanlagen1 Für die Erstellung neuer Biomasseanlagen und erhebliche Erweiterungen oder Erneuerungen von Biomasseanlagen kann ein Investitionsbeitrag in Anspruch genommen werden.2 Er beträgt höchstens 60 Prozent der anrechenbaren Investitionskosten.3 Für Anlagen, die teilweise fossile Brenn- oder Treibstoffe nutzen, kann kein Investitionsbeitrag in Anspruch genommen werden.

**art_27_a**
Art. 27a
		 Eingefügt durch Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	Investitionsbeitrag für Windenergieanlagen1 Für die Erstellung neuer Windenergieanlagen mit einer Leistung von mindestens 2 MW kann ein Investitionsbeitrag in Anspruch genommen werden.2 Er beträgt höchstens 60 Prozent der anrechenbaren Investitionskosten.3 Für die Projektierung neuer Windenergieanlagen kann ein Beitrag in Anspruch genommen werden. Er beträgt höchstens 40 Prozent der anrechenbaren Projektierungskosten und wird von einem allfälligen Investitionsbeitrag nach Absatz 1 in Abzug gebracht.
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).

**art_27_b**
Art. 27b
		 Eingefügt durch Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	Investitionsbeiträge für Geothermieanlagen1 Ein Investitionsbeitrag kann in Anspruch genommen werden für:a. die Prospektion von geothermischen Ressourcen;b. die Erschliessung von geothermischen Ressourcen;c. die Erstellung neuer Geothermieanlagen.2 Jeder Beitrag beträgt höchstens 60 Prozent der anrechenbaren Investitionskosten.3 Für die Projektierung neuer Geothermieanlagen kann ein Beitrag in Anspruch genommen werden. Er beträgt höchstens 40 Prozent der anrechenbaren Projektierungskosten und wird von einem allfälligen Investitionsbeitrag nach Absatz 1 Buchstabe c in Abzug gebracht.
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).

**art_28**
Art. 28Baubeginn1 Wer beabsichtigt, einen Investitionsbeitrag nach den Artikeln 26–27b in Anspruch zu nehmen, darf mit den Bau-, Erweiterungs- oder Erneuerungsarbeiten erst beginnen, nachdem das BFE eine Zusicherung abgegeben hat. Das BFE kann einen früheren Baubeginn bewilligen.
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	2 Wer ohne Zusicherung und ohne Bewilligung eines früheren Baubeginns mit den Bau-, Erweiterungs- oder Erneuerungsarbeiten einer Anlage beginnt, erhält keinen solchen Investitionsbeitrag.
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	3 Der Bundesrat kann diese Regeln auf die Einmalvergütung für Photovoltaikanlagen ab einer bestimmten Leistung ausdehnen.

**art_29**
Art. 29Einzelheiten
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	1 Der Bundesrat regelt die Einzelheiten für die Investitionsbeiträge nach diesem Kapitel, insbesondere:
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	a. das Antragsverfahren;b. die Ansätze für die Einmalvergütung und für die Investitionsbeiträge, einschliesslich der anrechenbaren Kosten, wobei er für die verschiedenen Technologien unterschiedliche Berechnungsmethoden vorsehen kann;c. die periodische Überprüfung und Anpassung dieser Ansätze;d. die Kriterien, anhand derer beurteilt wird, ob eine Erweiterung oder Erneuerung einer Anlage erheblich ist;e. die Kriterien, anhand derer Neuanlagen von erheblichen Erweiterungen oder Erneuerungen unterschieden werden.2 Bei der Festlegung der Ansätze orientiert sich der Bundesrat an den ungedeckten Kosten für die Erstellung neuer Anlagen oder die Erweiterung oder Erneuerung bestehender Anlagen.
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	3 Der Bundesrat kann zudem insbesondere vorsehen:
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	a. energetische, ökologische und andere Mindestanforderungen;b. die Anforderungen an den Betrieb und die Betriebstüchtigkeit der Anlagen;bbis.
		 Eingefügt durch Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	 eine konkrete Prüfung und Beurteilung einzelner Gesuche, wenn Anhaltspunkte vorliegen, dass bei einer Anlage keine ungedeckten Kosten vorliegen;c. eine Rückforderung der Einmalvergütung oder der Investitionsbeiträge, namentlich wenn die Bedingungen des Energiemarktes zu einer übermässigen Rentabilität führen;d. die für eine Einmalvergütung nötige Mindestgrösse einer Anlage;e. Höchstbeiträge;f. einen Ausschluss oder eine Kürzung der Einmalvergütung oder der Investitionsbeiträge, wenn anderweitig eine Finanzhilfe ausgerichtet wurde;g. eine Mindestdauer, während der ein Betreiber für eine Anlage, für die er schon eine Einmalvergütung oder einen Investitionsbeitrag erhalten hat, nicht erneut eine solche oder einen solchen in Anspruch nehmen kann;h.
		 Eingefügt durch Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	 unterschiedliche Kategorien innerhalb der einzelnen Technologien;i.
		 Eingefügt durch Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	 Ansätze nach dem Referenzanlagenprinzip für Investitionsbeiträge nach den Artikeln 26–27b bei bestimmten Leistungsklassen;j.
		 Eingefügt durch Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).
	 die Pflicht für Projektanten, die einen Investitionsbeitrag nach diesem Kapitel erhalten, dem Bund Daten und Informationen, die im öffentlichen Interesse stehen, zur Verfügung zu stellen.


### SuG (SR 616.1)

#### 3. Abschnitt: Zahlung und Rückforderung von Finanzhilfen und Abgeltungen

**art_23**
Art. 23Zahlungen1 Finanzhilfen und Abgeltungen dürfen frühestens ausbezahlt werden, wenn und soweit Aufwendungen unmittelbar bevorstehen.2 Vor der Festsetzung des endgültigen Betrages dürfen in der Regel höchstens 80 Prozent der Finanzhilfe oder Abgeltung ausbezahlt werden.

**art_24**
Art. 24VerzugszinsHat die zuständige Behörde die Finanzhilfe oder Abgeltung dem Empfänger nicht innert 60 Tagen nach deren Fälligkeit bezahlt, so schuldet sie ihm von diesem Zeitpunkt an einen Verzugszins von jährlich 5 Prozent.

**art_25**
Art. 25 Fassung gemäss Ziff. I 4 des BG vom 19. März 2021 über administrative Erleichterungen und eine Entlastung des Bundeshaushalts, in Kraft seit 1. Jan. 2022 (AS 2021 654;  BBl 2020 6985).Überprüfung der Aufgabenerfüllung1 Die zuständige Behörde überprüft, ob die Empfänger ihre Aufgaben gesetzmässig und zu den ihnen auferlegten Bedingungen erfüllen.2 Sie erstellt dazu risikoorientiert ausgestaltete Überprüfungskonzepte. 3 In diesen Konzepten ist insbesondere festzulegen:a. inwieweit Stichprobenkontrollen oder vertiefte Prüfungen vorzunehmen sind;b. wer die Überprüfung nach welchen Methoden vornimmt;c. wie die Überprüfung mit Prüfungstätigkeiten anderer, insbesondere kantonaler Behörden, zu koordinieren ist;d. wie das Ergebnis der Überprüfung zu dokumentieren ist.4 Für finanziell unbedeutende Leistungen, Pflichtbeiträge an internationale Organisationen und Leistungen an Empfänger, die einer umfassenden Aufsicht durch Bundesbehörden unterstehen, kann auf die Erstellung von Überprüfungskonzepten verzichtet werden.

**art_26**
Art. 26Baubeginn und Anschaffungen1 Der Gesuchsteller darf erst mit dem Bau beginnen oder grössere Anschaffungen tätigen, wenn ihm die Finanzhilfe oder Abgeltung endgültig oder dem Grundsatz nach zugesichert worden ist oder wenn ihm die zuständige Behörde dafür die Bewilligung erteilt hat.2 Die zuständige Behörde kann die Bewilligung erteilen, wenn es mit schwerwiegenden Nachteilen verbunden wäre, das Ergebnis der Prüfung der Gesuchsunterlagen abzuwarten. Die Bewilligung gibt keinen Anspruch auf die Finanzhilfe oder Abgeltung.3 Beginnt der Gesuchsteller ohne Bewilligung mit dem Bau oder tätigt er Anschaffungen, so werden ihm keine Leistungen gewährt. Bei Abgeltungen kann ihm die zuständige Behörde jedoch eine Leistung gewähren, wenn es die Umstände rechtfertigen.

**art_27**
Art. 27ProjektänderungenDer Empfänger darf wesentliche oder zu Mehrkosten führende Projektänderungen nur mit Genehmigung der zuständigen Behörde vornehmen.

**art_28 ⬅ ZITIERT**
Art. 28Nichterfüllung oder mangelhafte Erfüllung bei Finanzhilfen1 Erfüllt der Empfänger seine Aufgabe trotz Mahnung nicht, so zahlt die zuständige Behörde die Finanzhilfe nicht aus oder fordert sie samt einem Zins von jährlich 5 Prozent seit der Auszahlung zurück.2 Erfüllt der Empfänger seine Aufgabe trotz Mahnung mangelhaft, so kürzt die zuständige Behörde die Finanzhilfe angemessen oder fordert sie teilweise samt einem Zins von jährlich 5 Prozent seit der Auszahlung zurück.3 In Härtefällen kann auf eine Rückforderung ganz oder teilweise verzichtet werden.4 Vorbehalten bleibt die Durchsetzung der Vertragserfüllung bei vertraglichen Finanzhilfen.

**art_29**
Art. 29Zweckentfremdung und Veräusserung bei Finanzhilfen1 Wird ein Objekt (Grundstück, Baute, Werk, bewegliche Sache) seinem Zweck entfremdet oder veräussert, so fordert die zuständige Behörde die Finanzhilfe zurück. Die Rückforderung bemisst sich nach dem Verhältnis zwischen der bestimmungsgemässen und der tatsächlichen Verwendungsdauer. In Härtefällen kann die Rückforderung ermässigt werden.2 Die zuständige Behörde kann bei Veräusserungen ganz oder teilweise auf die Rückforderung verzichten, wenn der Erwerber die Voraussetzungen für die Finanzhilfe erfüllt und alle Verpflichtungen des Empfängers übernimmt.3 Der Empfänger muss Zweckentfremdungen und Veräusserungen unverzüglich der zuständigen Behörde schriftlich melden.

**art_30**
Art. 30Widerruf von Finanzhilfe- und Abgeltungsverfügungen1 Die zuständige Behörde widerruft eine Finanzhilfe- oder Abgeltungsverfügung, wenn sie die Leistung in Verletzung von Rechtsvorschriften oder aufgrund eines unrichtigen oder unvollständigen Sachverhalts zu Unrecht gewährt hat.2 Sie verzichtet auf den Widerruf, wenn:a. der Empfänger aufgrund der Verfügung Massnahmen getroffen hat, die nicht ohne unzumutbare finanzielle Einbussen rückgängig gemacht werden können;b. die Rechtsverletzung für ihn nicht leicht erkennbar war;c. eine allfällig unrichtige oder unvollständige Feststellung des Sachverhalts nicht auf schuldhaftes Handeln des Empfängers zurückzuführen ist.2bis Finanzhilfen können ganz oder teilweise entzogen oder zurückgefordert werden, wenn der Empfänger bei der Verwendung dieser Mittel gegen beschaffungsrechtliche Vorgaben verstösst. Eingefügt durch Anhang 7 Ziff. II 4 des BG vom 21. Juni 2019 über das öffentliche Beschaffungswesen, in Kraft seit 1. Jan. 2021 (AS 2020 641; BBl 2017 1851).3 Mit dem Widerruf fordert die Behörde die bereits ausgerichteten Leistungen zurück. Hat der Empfänger schuldhaft gehandelt, so erhebt sie zudem einen Zins von jährlich 5 Prozent seit der Auszahlung.4 Vorbehalten bleiben Rückforderungen nach Artikel 12 des Verwaltungsstrafrechtsgesetzes vom 22. März 1974 SR 313.0.

**art_31**
Art. 31Rücktritt von Finanzhilfe- und AbgeltungsverträgenArtikel 30 gilt sinngemäss für Finanzhilfe- und Abgeltungsverträge. Anstelle des Widerrufs erklärt die zuständige Behörde den Rücktritt vom Vertrag.


### VwVG (SR 172.021)

#### Zweiter Abschnitt: Allgemeine Verfahrensgrundsätze (Auszug, 45 Art. total)

*[... 19 weitere Artikel ausgelassen ...]*

**art_22**
Art. 221 Eine gesetzliche Frist kann nicht erstreckt werden.2 Eine behördlich angesetzte Frist kann aus zureichenden Gründen erstreckt werden, wenn die Partei vor Ablauf der Frist darum nachsucht.

**art_22_a**
Art. 22a Eingefügt durch Anhang Ziff. 3 des BG vom 4. Okt. 1991, in Kraft seit 15. Febr. 1992  (AS 1992 288 337 Art. 2 Abs. 1 Bst. b; BBl 1991 II 465).1 Gesetzliche oder behördliche Fristen, die nach Tagen bestimmt sind, stehen still:a. vom siebten Tag vor Ostern bis und mit dem siebten Tag nach Ostern;b. vom 15. Juli bis und mit 15. August;c. Fassung gemäss Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202). vom 18. Dezember bis und mit dem 2. Januar.2 Absatz 1 gilt nicht in Verfahren betreffend:a. die aufschiebende Wirkung und andere vorsorgliche Massnahmen;b. die öffentlichen Beschaffungen. Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  (AS 2006 2197 1069; BBl 2001 4202).Fassung gemäss Anhang 7 Ziff. II 1 des BG vom 21. Juni 2019 über das öffentliche Beschaffungswesen, in Kraft seit 1. Jan. 2021  (AS 2020 641; BBl 2017 1851).

**art_23**
Art. 23Die Behörde, die eine Frist ansetzt, droht gleichzeitig die Folgen der Versäumnis an; im Versäumnisfalle treten nur die angedrohten Folgen ein.

**art_24 ⬅ ZITIERT**
Art. 241 Ist der Gesuchsteller oder sein Vertreter unverschuldeterweise abgehalten worden, binnen Frist zu handeln, so wird diese wieder hergestellt, sofern er unter Angabe des Grundes innert 30 Tagen nach Wegfall des Hindernisses darum ersucht und die versäumte Rechtshandlung nachholt; vorbehalten bleibt Artikel 32 Absatz 2. Fassung gemäss Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).2 Absatz 1 ist nicht anwendbar auf Fristen, die in Patentsachen gegenüber dem Eidgenössischen Institut für geistiges Eigentum zu wahren sind. Eingefügt durch Ziff. II des BG vom 17. Dez. 1976 über die Änderung des BG betreffend die Erfindungspatente, in Kraft seit 1. Jan. 1978 (AS 1977 1997; BBl 1976 II 1).

**art_25**
Art. 251 Die in der Sache zuständige Behörde kann über den Bestand, den Nichtbestand oder den Umfang öffentlichrechtlicher Rechte oder Pflichten von Amtes wegen oder auf Begehren eine Feststellungsverfügung treffen.2 Dem Begehren um eine Feststellungsverfügung ist zu entsprechen, wenn der Gesuchsteller ein schutzwürdiges Interesse nachweist.3 Keiner Partei dürfen daraus Nachteile erwachsen, dass sie im berechtigten Vertrauen auf eine Feststellungsverfügung gehandelt hat.

**art_25_a**
Art. 25a Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).1 Wer ein schutzwürdiges Interesse hat, kann von der Behörde, die für Handlungen zuständig ist, welche sich auf öffentliches Recht des Bundes stützen und Rechte oder Pflichten berühren, verlangen, dass sie:a. widerrechtliche Handlungen unterlässt, einstellt oder widerruft;b. die Folgen widerrechtlicher Handlungen beseitigt;c. die Widerrechtlichkeit von Handlungen feststellt.2 Die Behörde entscheidet durch Verfügung.

**art_26**
Art. 261 Die Partei oder ihr Vertreter hat Anspruch darauf, in ihrer Sache folgende Akten am Sitze der verfügenden oder einer durch diese zu bezeichnenden kantonalen Behörde einzusehen:a. Eingaben von Parteien und Vernehmlassungen von Behörden;b. alle als Beweismittel dienenden Aktenstücke;c. Niederschriften eröffneter Verfügungen.1bis Die Behörde kann die Aktenstücke auf elektronischem Weg zur Einsichtnahme zustellen, wenn die Partei oder ihr Vertreter damit einverstanden ist. Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).2 Die verfügende Behörde kann eine Gebühr für die Einsichtnahme in die Akten einer erledigten Sache beziehen; der Bundesrat regelt die Bemessung der Gebühr.

*[... 20 weitere Artikel bis Ende des Abschnitts ...]*


---

## Zu prüfende Fragen und System-Antworten


### CL-FOERD-01: Wie berechnet sich die Einmalvergütung für meine neue 15-kWp-Anlage exakt, wenn man den Grundsatzartikel im Energiegesetz mit den detaillierten Berechnungsformeln und Basisbeiträgen in den laufend angepassten Anhängen der EnFV kombiniert?

**Abgerufene Normen:** EnG Art. 25 Abs. 1, EnFV Art. 38 Abs. 1, EnFV Anhang 2.1 Ziff. 2.8, EnFV Anhang 2.1 Ziff. 2.9, EnG Art. 25 Abs. 3, EnFV Anhang 2.1 Ziff. 2.10, EnFV Art. 36, EnG Art. 25 Abs. 2, EnFV Art. 34 Abs. 3, EnFV Art. 35, EnFV Art. 41

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Nach Art. 25 Abs. 1 des Energiegesetzes (EnG) haben Betreiber von neuen Photovoltaikanlagen Anspruch auf eine Einmalvergütung. Die Höhe dieser Vergütung wird gemäss Art. 38 Abs. 1 der Energieförderungsverordnung (EnFV) durch den Bundesrat festgelegt und setzt sich aus einem Grundbeitrag und einem Leistungsbeitrag pro installierte Kilowatt-Peak (kWp) zusammen. Gemäss Anhang 2.1 Ziffer 2.8 und 2.9 EnFV entfällt der Grundbeitrag für Anlagen mit einer Leistung von mehr als 5 kWp. Für Anlagen ohne Eigenverbrauch (Volleinspeiser) sieht Art. 25 Abs. 3 EnG erhöhte Sätze vor, die in Anhang 2.1 Ziffer 2.10 EnFV konkretisiert werden.
UNTERSATZ (SUBSUMTION)
Die vorliegende Photovoltaikanlage verfügt über eine Leistung von 15 kWp. Damit erfüllt sie die Mindestgrösse von 2 kW gemäss Art. 36 EnFV. Da die Leistung 5 kWp übersteigt, beträgt der Grundbeitrag gemäss den aktuellen Sätzen in Anhang 2.1 EnFV 0 CHF. Bei einer angebauten oder freistehenden Anlage mit Eigenverbrauch beläuft sich der Leistungsbeitrag auf 380 CHF/kWp (Total: 15 * 380 = 5'700 CHF). Bei einer integrierten Anlage (Indach) beträgt der Satz 420 CHF/kWp (Total: 15 * 420 = 6'300 CHF). Wird die Anlage als Volleinspeiser ohne Eigenverbrauch betrieben, kommt der erhöhte Satz von 450 CHF/kWp zur Anwendung (Total: 15 * 450 = 6'750 CHF).
RECHTSFOLGE (KONKLUSION)
Der Betreiber der 15-kWp-Anlage hat Anspruch auf eine Einmalvergütung in der Höhe von 5'700 CHF (angebaut), 6'300 CHF (integriert) oder 6'750 CHF (Volleinspeiser), sofern die Anlage nach dem 1. April 2024 in Betrieb genommen wurde und die Gesuchstellung nach der Inbetriebnahme gemäss Art. 41 EnFV erfolgt.
SCHRANKEN
Art. 25 Abs. 2 EnG – Die Einmalvergütung darf höchstens 30 % der Investitionskosten von Referenzanlagen decken. – in_kraft
Art. 25 Abs. 3 EnG – Für Anlagen ohne Eigenverbrauch gilt ein Kostendeckel von 60 %. – in_kraft
Art. 34 Abs. 3 EnFV – Rückforderung der Vergütung bei übermässiger Rentabilität möglich. – in_kraft
Art. 35 EnFV – Einjährige Sperrfrist für die Anmeldung weiterer Anlagen ohne Eigenverbrauch auf demselben Grundstück. – in_kraft

---


### CL-PV-05: Unter welchen Bedingungen verfällt mein Anspruch auf die Einmalvergütung (KLEIV) wegen Lieferverzögerungen, und auf welche Ausnahmeregelungen zu Fristverlängerungen verweist die EnFV im allgemeinen Subventionsgesetz (SuG) oder Verwaltungsverfahrensgesetz (VwVG)?

**Abgerufene Normen:** EnFV Art. 38, EnFV Art. 45 Abs. 1 Bst. a, EnFV Art. 46 Abs. 3 Bst. b, EnFV Art. 34 Abs. 1, SuG Art. 28 Abs. 1, EnFV Art. 45 Abs. 4, VwVG Art. 24 Abs. 1, EnFV Art. 46, SuG Art. 28 Abs. 3

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Der Anspruch auf die Einmalvergütung für kleine Photovoltaikanlagen (KLEIV) richtet sich nach Art. 38 EnFV. Gemäss Art. 45 Abs. 1 Bst. a EnFV müssen diese Anlagen spätestens 12 Monate nach der Zusicherung in Betrieb genommen werden. Wird diese Frist nicht eingehalten, sieht Art. 46 Abs. 3 Bst. b EnFV den Widerruf der Zusicherung und die Abweisung des Gesuchs vor. Das Subventionsgesetz (SuG) findet über den Verweis in Art. 34 Abs. 1 EnFV ergänzend Anwendung, wobei Art. 28 Abs. 1 SuG den Verfall oder die Rückforderung der Finanzhilfe bei Nichterfüllung der Aufgabe vorsieht. Zur Abfederung von Säumnisfolgen sieht Art. 45 Abs. 4 EnFV eine Fristerstreckung und Art. 24 Abs. 1 VwVG eine Fristwiederherstellung bei unverschuldeten Hindernissen vor.
UNTERSATZ (SUBSUMTION)
Lieferverzögerungen, die dazu führen, dass eine Anlage nicht innerhalb der 12-monatigen Frist nach Art. 45 Abs. 1 Bst. a EnFV in Betrieb genommen werden kann, stellen einen Grund für den Verfall des Anspruchs dar, sofern keine prozessualen Gegenmassnahmen ergriffen werden. Da der Antragsteller gemäss Art. 45 Abs. 4 EnFV bei unverschuldeten Verzögerungen eine Fristerstreckung verlangen kann, muss geprüft werden, ob die Lieferverzögerung ausserhalb seiner Kontrolle lag. Wird ein solches Gesuch nicht vor Ablauf der Frist gestellt, tritt die Rechtsfolge des Art. 46 EnFV (Widerruf) ein. In diesem Fall verbleibt lediglich die ausserordentliche Wiederherstellung nach Art. 24 VwVG, sofern das Hindernis (die Lieferverzögerung bzw. deren Folgen) unverschuldet war und das Gesuch innert 30 Tagen nach Wegfall des Hindernisses eingereicht wird.
RECHTSFOLGE (KONKLUSION)
Der Anspruch auf die Einmalvergütung verfällt zwingend, wenn die Anlage nicht innert 12 Monaten in Betrieb genommen wird und kein rechtzeitiges Gesuch um Fristerstreckung (vor Fristablauf gem. EnFV) oder ein begründetes Gesuch um Fristwiederherstellung (nach Fristablauf gem. VwVG) gutgeheissen wird. Die Zusicherung wird in diesen Fällen widerrufen.
SCHRANKEN
Art. 45 Abs. 4 EnFV – Ein Gesuch um ordentliche Fristerstreckung muss zwingend vor Ablauf der ursprünglichen Frist eingereicht werden. – in_kraft
Art. 24 Abs. 1 VwVG – Eine Wiederherstellung der Frist nach Ablauf ist nur bei unverschuldetem Hindernis und innerhalb von 30 Tagen nach dessen Wegfall möglich. – in_kraft
Art. 28 Abs. 3 SuG – Härtefallklausel: Auf Rückforderungen kann bei Vorliegen eines Härtefalls ganz oder teilweise verzichtet werden. – in_kraft

---
