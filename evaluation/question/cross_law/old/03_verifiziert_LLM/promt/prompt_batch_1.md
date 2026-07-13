# Verifikation Batch 1: ZEV-Komplex (EnG + EnV + OR)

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


### EnG (SR 730.0)

#### 3. Kapitel: Einspeisung netzgebundener Energie und Eigenverbrauch

**art_15**
Art. 15Abnahme- und Vergütungspflicht1 Netzbetreiber haben die ihnen angebotene Elektrizität und das ihnen angebotene erneuerbare Gas in ihrem Netzgebiet abzunehmen und, wenn sie sich mit dem Produzenten über die Vergütung nicht einigen können, zu einem schweizweit harmonisierten Preis zu vergüten.
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	1bis Die Vergütung für Elektrizität aus erneuerbaren Energien richtet sich nach dem vierteljährlich gemittelten Marktpreis zum Zeitpunkt der Einspeisung. Der Bundesrat legt für Anlagen mit einer Leistung von weniger als 150 kW Minimalvergütungen fest. Diese orientieren sich an der Amortisation von Referenzanlagen über ihre Lebensdauer.
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).  Berichtigt von der RedK der BVers am 22. Febr. 2024 (Art. 58 Abs. 1 ParlG; SR 171.10).
	1ter Die Vergütung für Elektrizität aus Wärme-Kraft-Kopplungsanlagen richtet sich nach dem Marktpreis im Zeitpunkt der Einspeisung.
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien (AS 2024 679; BBl 2021 1666). Fassung gemäss Ziff. I des BG vom 26. Sept. 2025, in Kraft seit 1. April 2026 (AS 2026 99; BBl 2023 1602).
	1quater Die Vergütung für erneuerbares Gas orientiert sich am Preis, den der Netzbetreiber für den Kauf bei einem Dritten zu bezahlen hätte.
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	2 Die Pflicht zur Abnahme und Vergütung von Elektrizität gilt nur, wenn diese aus Anlagen stammt mit einer Leistung von höchstens 3 MW oder einer jährlichen Produktion, abzüglich eines allfälligen Eigenverbrauchs, von höchstens 5000 MWh.3 Die nach den Absätzen 1−1ter übernommene und vergütete Elektrizität können die Netzbetreiber für die Belieferung ihren festen Endverbrauchern nach Artikel 6 des Stromversorgungsgesetzes vom 23. März 2007
		  SR 734.7
	 (StromVG) verrechnen.
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	4 Die Absätze 1−3 sind nicht anwendbar, solange die Produzenten am Einspeisevergütungssystem nach Artikel 19 teilnehmen oder Betriebskostenbeiträge nach Artikel 33a erhalten.
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).

**art_16**
Art. 16Eigenverbrauch1 Die Betreiber von Anlagen dürfen die selbst produzierte Energie am Ort der Produktion ganz oder teilweise selber verbrauchen. Sie dürfen die selbst produzierte Energie auch zum Verbrauch am Ort der Produktion ganz oder teilweise veräussern. Beides gilt als Eigenverbrauch. Der Bundesrat erlässt Bestimmungen zur Definition und Eingrenzung des Orts der Produktion; er kann die Nutzung von Anschlussleitungen erlauben.
		 Fassung des vierten Satzes gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	2 Absatz 1 gilt auch für Betreiber von Anlagen, die am Einspeisevergütungssystem (Art. 19) teilnehmen oder einen Investitionsbeitrag nach dem 5. Kapitel oder einen Betriebskostenbeitrag (Art. 33a) in Anspruch nehmen.
		 Fassung gemäss Ziff. I des BG vom 1. Okt. 2021, in Kraft seit 1. Jan. 2023  (AS 2022 729; BBl 2021 1314, 1316).

**art_17 ⬅ ZITIERT**
Art. 17Zusammenschluss zum Eigenverbrauch1 Sind am Ort der Produktion mehrere Grundeigentümerinnen und Grundeigentümer Endverbraucherinnen und Endverbraucher, so können sie sich zum gemeinsamen Eigenverbrauch zusammenschliessen, sofern die gesamte Produktionsleistung im Verhältnis zur Anschlussleistung des Zusammenschlusses erheblich ist.
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	 Dazu treffen sie mit dem Anlagebetreiber und unter sich eine Vereinbarung.2 Grundeigentümerinnen und Grundeigentümer können einen gemeinsamen Eigenverbrauch am Ort der Produktion auch für Endverbraucherinnen und Endverbraucher vorsehen, die zu ihnen in einem Miet- oder Pachtverhältnis stehen. Sie sind für die Versorgung der am Zusammenschluss Beteiligten verantwortlich. Artikel 6 oder 7 StromVG
		  SR 734.7
	 gilt sinngemäss.
		 Fassung des dritten Satzes gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	 Der Bundesrat kann in Bezug auf die Rechte und Pflichten nach den Artikeln 6 und 7 StromVG Ausnahmen vorsehen.3 Mieterinnen oder Mieter oder Pächterinnen oder Pächter haben bei der Einführung des gemeinsamen Eigenverbrauchs durch die Grundeigentümerin oder den Grundeigentümer die Möglichkeit, sich für die Grundversorgung durch den Netzbetreiber nach Artikel 6 oder 7 StromVG zu entscheiden. Sie können diesen Anspruch zu einem späteren Zeitpunkt nur noch geltend machen, wenn die Grundeigentümerin oder der Grundeigentümer den Pflichten nach Absatz 2 nicht nachkommt. Sie behalten grundsätzlich ihren Anspruch auf Netzzugang nach Artikel 13 StromVG.4 Die Grundeigentümerinnen und Grundeigentümer haben die mit der Einführung des gemeinsamen Eigenverbrauchs verbundenen Kosten selber zu tragen, soweit sie nicht durch das Netznutzungsentgelt gedeckt sind (Art. 14 StromVG). Sie dürfen diese Kosten nicht unmittelbar auf Mieterinnen und Mieter oder Pächterinnen und Pächter überwälzen.
		 Fassung des zweiten Satzes gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).

**art_18 ⬅ ZITIERT**
Art. 18Aussenverhältnis und weitere Einzelheiten
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	1 Nach dem Zusammenschluss sind die Endverbraucherinnen und die Endverbraucher hinsichtlich des Elektrizitätsbezugs aus dem Netz gemeinsam wie eine einzige Endverbraucherin oder ein einziger Endverbraucher zu behandeln.
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	2 Der Bundesrat kann Bestimmungen erlassen, insbesondere:a. zur Prävention von Missbräuchen gegenüber Mieterinnen und Mietern sowie Pächterinnen und Pächtern;b. zu den Bedingungen, unter denen Mieterinnen und Mieter sowie Pächterinnen und Pächter Ansprüche, die sie aufgrund des StromVG haben, geltend machen können;c. zu den Bedingungen und dem Messverfahren beim Einsatz von Elektrizitätsspeichern im Rahmen des Eigenverbrauchs.

**art_18_a**
Art. 18a
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	Energieeinspeisung durch den Bund1 Der Bund darf Elektrizität und andere netzgebundene Energien, die er zur Deckung des Energiebedarfs seiner Verwaltungseinheiten produziert, zu Marktpreisen verkaufen, wenn er diese Energien nicht selbst verwenden kann.2 Das UVEK schränkt solche Verkäufe ein, falls sie die Marktpreise wesentlich beeinflussen würden.3 Der Bundesrat regelt die Verwendung der für die Energieproduktion ausgestellten Herkunftsnachweise und der Erträge, die aus dem Verkauf der Energie erzielt werden.


### EnV (SR 730.01)

#### 2. Abschnitt: Eigenverbrauch

**art_14 ⬅ ZITIERT**
Art. 14
		 Fassung gemäss Ziff. I der V vom 23. Nov. 2022, in Kraft seit 1. Jan. 2023  (AS 2022 783).
	Ort der Produktion1 Als Ort der Produktion gilt das Grundstück, auf dem die Produktionsanlage liegt.2 Der Ort der Produktion kann weitere Grundstücke umfassen, sofern die selber produzierte Elektrizität auch auf diesen Grundstücken ohne Inanspruchnahme des Verteilnetzes verbraucht werden kann.3 Auf der Spannungsebene unter 1 kV können die Anschlussleitung und die lokale elektrische Infrastruktur beim Netzanschlusspunkt für den Eigenverbrauch genutzt werden.
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).

**art_15 ⬅ ZITIERT**
Art. 15
		 Fassung gemäss Ziff. I der V vom 27. Febr. 2019, in Kraft seit 1. April 2019  (AS 2019 913).
	Voraussetzung für den Zusammenschluss zum Eigenverbrauch1 Der Zusammenschluss zum Eigenverbrauch ist zulässig, sofern die Produktionsleistung der Anlage oder der Anlagen bei mindestens 10 Prozent der Anschlussleistung des Zusammenschlusses liegt.2 Anlagen, die während höchstens 500 Stunden pro Jahr betrieben werden, werden für die Bestimmung der Produktionsleistung nicht berücksichtigt.3 Erfüllt ein Zusammenschluss zum Eigenverbrauch die Voraussetzung nach Absatz 1 in einem späteren Zeitpunkt nicht mehr, so kann er nur dann weitergeführt werden, wenn die Gründe für die Veränderung bei den bestehenden Teilnehmern eingetreten sind.

**art_16 ⬅ ZITIERT**
Art. 16
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).
	Teilnahme von Mieterinnen und Mietern sowie Pächterinnen und Pächtern am Zusammenschluss1 Beim Zusammenschluss zum Eigenverbrauch ist mindestens schriftlich festzuhalten:a. wer den Zusammenschluss gegen aussen vertritt;b. die Art und Weise der Messung des internen Verbrauchs, der Datenbereitstellung, der Verwaltung und der Abrechnung;c. das Stromprodukt, das extern bezogen werden soll, sowie die Modalitäten bei einem Wechsel dieses Produkts.2 Mieterinnen und Mieter sowie Pächterinnen und Pächter können ihre Teilnahme am Zusammenschluss nur dann beenden, wenn:a. sie Anspruch auf Netzzugang (Art. 17 Abs. 3 EnG) haben und diesen für sich geltend machen wollen; oderb. die Grundeigentümerin oder der Grundeigentümer entweder keine angemessene Versorgung mit Elektrizität gewährleisten kann oder die Vorgaben nach Artikel 16a und 16b nicht einhält.3 Die Beendigung der Teilnahme am Zusammenschluss ist der Grundeigentümerin oder dem Grundeigentümer drei Monate im Voraus schriftlich und begründet mitzuteilen.4 Grundeigentümerinnen und Grundeigentümer, die für die Versorgung von Mieterinnen und Mietern sowie von Pächterinnen und Pächtern zuständig sind, sind von der Pflicht, die Tarife zu veröffentlichen und eine Kostenträgerrechnung nach Artikel 4 StromVV
		 SR 734.71
	 zu führen, befreit.

**art_16_a**
Art. 16a
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).
	Abrechnung der externen Kosten eines Zusammenschlusses1 Als externe Kosten eines Zusammenschlusses gelten die Kosten, die anfallen für:a. die extern bezogene Elektrizität sowie die Kosten der Netznutzung und der Messung des Zusammenschlusses einschliesslich aller Abgaben;b. ein allfälliges Netz für die interne Stromverteilung in dem Umfang, in dem das Netz der Verteilung der extern bezogenen Elektrizität dient.2 Die Grundeigentümerin oder der Grundeigentümer stellt den Mieterinnen und Mietern sowie den Pächterinnen und Pächtern die externen Kosten mit Ausnahme der Kosten für die Messung des Zusammenschlusses verbrauchsabhängig in Rechnung.3 Fallen Kosten nach Absatz 1 Buchstabe b an, so darf die Grundeigentümerin oder der Grundeigentümer der Mieterin oder dem Mieter oder der Pächterin oder dem Pächter keine höheren Kosten in Rechnung stellen, als für die entsprechende Menge Elektrizität bei Nichtteilnahme am Zusammenschluss anfallen würden.

**art_16_b**
Art. 16b
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).
	Abrechnung der internen Kosten eines Zusammenschlusses1 Als interne Kosten eines Zusammenschlusses gelten die Kosten, die anfallen für:a. die intern produzierte Energie;b. die interne Messung, die Datenbereitstellung und die Abrechnung des Zusammenschlusses;c. ein allfälliges Netz für die interne Stromverteilung in dem Umfang, in dem das Netz der Verteilung der intern produzierten Elektrizität dient.2 Die Grundeigentümerin oder der Grundeigentümer kann der Mieterin oder dem Mieter sowie der Pächterin oder dem Pächter die internen Kosten pauschal in der Höhe von höchstens 80 Prozent der Kosten, die dieser oder diesem für die entsprechende Menge Elektrizität bei Nichtteilnahme am Zusammenschluss anfallen würden, in Rechnung stellen.3 Die Grundeigentümerin oder der Grundeigentümer kann der Mieterin oder dem Mieter oder der Pächterin oder dem Pächter die effektiv angefallenen Kosten in Rechnung stellen. Dabei gilt:a. Die Erlöse aus dem externen Verkauf von intern produzierter Energie sind von den internen Kosten abzuziehen.b. Die Grundeigentümerin oder der Grundeigentümer darf die internen Kosten abzüglich der Erlöse nach Buchstabe a nur bis zu dem Betrag in Rechnung stellen, der für die entsprechende Menge Elektrizität bei Nichtteilnahme am Zusammenschluss anfallen würde.c. Sind die internen Kosten abzüglich der Erlöse nach Buchstabe a tiefer als der Höchstbetrag nach Buchstabe b, so darf die Grundeigentümerin oder der Grundeigentümer zusätzlich die Hälfte der Differenz in Rechnung stellen.

**art_17**
Art. 17Einsatz von Stromspeichern bei Zusammenschlüssen zum Eigenverbrauch1 Wer einen Stromspeicher einsetzt, muss auf eigene Kosten Massnahmen ergreifen, um störende technische Einwirkungen auf den Netzanschlusspunkt zu vermeiden.2 Der Netzbetreiber muss Stromspeicher zu den gleichen technischen Bedingungen anschliessen wie einen vergleichbaren Erzeuger oder Endverbraucher.3 Stromspeicher, die Elektrizität entweder nur aus dem Verteilnetz beziehen oder nur in das Verteilnetz einspeisen, müssen nicht separat gemessen werden.4 Der Netzbetreiber hat die Messgeräte am Messpunkt nach Artikel 2 Absatz 1 Buchstabe c StromVV
		 SR 734.71
	 saldierend über alle Phasen zu betreiben.

**art_18**
Art. 18Verhältnis zum Netzbetreiber1 Grundeigentümerinnen und Grundeigentümer haben dem Netzbetreiber je drei Monate im Voraus Folgendes mitzuteilen:a.
		 Fassung gemäss Ziff. I der V vom 24. Nov. 2021, in Kraft seit 1. Jan. 2022  (AS 2021 828).
	 die Bildung eines Zusammenschlusses zum Eigenverbrauch, die Vertreterin oder den Vertreter dieses Zusammenschlusses sowie daran teilnehmende Mieterinnen und Mieter oder Pächterinnen und Pächter, die nach der Bildung des Zusammenschlusses nicht mehr als Endverbraucherinnen oder Endverbraucher auftreten;b. die Auflösung eines Zusammenschlusses;c. den Einsatz eines Speichers und dessen Verwendungsart;d.
		 Eingefügt durch Ziff. I der V vom 27. Febr. 2019, in Kraft seit 1. April 2019  (AS 2019 913).
	 die Unterschreitung des Wertes nach Artikel 15 Absatz 1.2 Grundeigentümerinnen und Grundeigentümer haben eine allfällige Beendigung der Teilnahme einer Mieterin oder eines Mieters oder einer Pächterin oder eines Pächters am Zusammenschluss dem Netzbetreiber unverzüglich mitzuteilen. Der Netzbetreiber hat die betreffenden Mieterinnen und Mieter sowie Pächterinnen und Pächter innert drei Monaten in die Grundversorgung nach Artikel 6 oder 7 StromVG aufzunehmen.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).
	3 Ist die Grundeigentümerin oder der Grundeigentümer nicht in der Lage, die Mitglieder und Teilnehmerinnen und Teilnehmer des Zusammenschlusses mit Elektrizität zu versorgen, so hat der Netzbetreiber die Versorgung umgehend sicherzustellen.4 Die dem Netzbetreiber aufgrund der Absätze 2 und 3 anfallenden Kosten hat die Grundeigentümerin oder der Grundeigentümer zu tragen.5 Der Netzbetreiber hat der Grundeigentümerin oder dem Grundeigentümer innerhalb von 15 Arbeitstagen die Informationen mitzuteilen, die für die Bildung eines Zusammenschlusses zum Eigenverbrauch unter Inanspruchnahme von Anschlussleitungen notwendig sind.
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).
	6 Er hat den Verbrauch der Endverbraucherinnen und Endverbraucher, die nicht an einem Zusammenschluss zum Eigenverbrauchs teilnehmen, separat abzurechnen.
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).
	7 Er hat dem Zusammenschluss die für die Abrechnung notwendigen Lastgangdaten der Messung der Produktion und des Verbrauchs der einzelnen Teilnehmenden unentgeltlich zur Verfügung zu stellen.
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).


### OR (SR 220)

#### Erster Abschnitt: Allgemeine Bestimmungen (Auszug, 57 Art. total)

*[... 8 weitere Artikel ausgelassen ...]*

**art_256_b**
Art. 256bDer Vermieter trägt die mit der Sache verbundenen Lasten und öffentlichen Abgaben.

**art_257**
Art. 257Der Mietzins ist das Entgelt, das der Mieter dem Vermieter für die Überlassung der Sache schuldet.

**art_257_a**
Art. 257a1 Die Nebenkosten sind das Entgelt für die Leistungen des Vermieters oder eines Dritten, die mit dem Gebrauch der Sache zusammenhängen.2 Der Mieter muss die Nebenkosten nur bezahlen, wenn er dies mit dem Vermieter besonders vereinbart hat.

**art_257_b ⬅ ZITIERT**
Art. 257b1 Bei Wohn- und Geschäftsräumen sind die Nebenkosten die tatsächlichen Aufwendungen des Vermieters für Leistungen, die mit dem Gebrauch zusammenhängen, wie Heizungs-, Warmwasser- und ähnliche Betriebskosten, sowie für öffentliche Abgaben, die sich aus dem Gebrauch der Sache ergeben.2 Der Vermieter muss dem Mieter auf Verlangen Einsicht in die Belege gewähren.

**art_257_c**
Art. 257cDer Mieter muss den Mietzins und allenfalls die Nebenkosten am Ende jedes Monats, spätestens aber am Ende der Mietzeit bezahlen, wenn kein anderer Zeitpunkt vereinbart oder ortsüblich ist.

**art_257_d**
Art. 257d1 Ist der Mieter nach der Übernahme der Sache mit der Zahlung fälliger Mietzinse oder Nebenkosten im Rückstand, so kann ihm der Vermieter schriftlich eine Zahlungsfrist setzen und ihm androhen, dass bei unbenütztem Ablauf der Frist das Mietverhältnis gekündigt werde. Diese Frist beträgt mindestens zehn Tage, bei Wohn- und Geschäftsräumen mindestens 30 Tage.2 Bezahlt der Mieter innert der gesetzten Frist nicht, so kann der Vermieter fristlos, bei Wohn- und Geschäftsräumen mit einer Frist von mindestens 30 Tagen auf Ende eines Monats kündigen.

**art_257_e**
Art. 257e1 Leistet der Mieter von Wohn- oder Geschäftsräumen eine Sicherheit in Geld oder in Wertpapieren, so muss der Vermieter sie bei einer Bank auf einem Sparkonto oder einem Depot, das auf den Namen des Mieters lautet, hinterlegen.2 Bei der Miete von Wohnräumen darf der Vermieter höchstens drei Monatszinse als Sicherheit verlangen.3 Die Bank darf die Sicherheit nur mit Zustimmung beider Parteien oder gestützt auf einen rechtskräftigen Zahlungsbefehl oder auf ein rechtskräftiges Gerichtsurteil herausgeben. Hat der Vermieter innert einem Jahr nach Beendigung des Mietverhältnisses keinen Anspruch gegenüber dem Mieter rechtlich geltend gemacht, so kann dieser von der Bank die Rückerstattung der Sicherheit verlangen.4 Die Kantone können ergänzende Bestimmungen erlassen.

*[... 43 weitere Artikel bis Ende des Abschnitts ...]*

#### Dreiundzwanzigster Titel: Die einfache Gesellschaft (Auszug, 22 Art. total)

*[... 1 weitere Artikel ausgelassen ...]*

**art_530 ⬅ ZITIERT**
Art. 5301 Gesellschaft ist die vertragsmässige Verbindung von zwei oder mehreren Personen zur Erreichung eines gemeinsamen Zweckes mit gemeinsamen Kräften oder Mitteln.2 Sie ist eine einfache Gesellschaft im Sinne dieses Titels, sofern dabei nicht die Voraussetzungen einer andern durch das Gesetz geordneten Gesellschaft zutreffen.

**art_531**
Art. 5311 Jeder Gesellschafter hat einen Beitrag zu leisten, sei es in Geld, Sachen, Forderungen oder Arbeit.2 Ist nicht etwas anderes vereinbart, so haben die Gesellschafter gleiche Beiträge, und zwar in der Art und dem Umfange zu leisten, wie der vereinbarte Zweck es erheischt.3 In Bezug auf die Tragung der Gefahr und die Gewährspflicht finden, sofern der einzelne Gesellschafter den Gebrauch einer Sache zu überlassen hat, die Grundsätze des Mietvertrages und, sofern er Eigentum zu übertragen hat, die Grundsätze des Kaufvertrages entsprechende Anwendung.

**art_532**
Art. 532Jeder Gesellschafter ist verpflichtet, einen Gewinn, der seiner Natur nach der Gesellschaft zukommt, mit den andern Gesellschaftern zu teilen.

**art_533**
Art. 5331 Wird es nicht anders vereinbart, so hat jeder Gesellschafter, ohne Rücksicht auf die Art und Grösse seines Beitrages, gleichen Anteil an Gewinn und Verlust.2 Ist nur der Anteil am Gewinne oder nur der Anteil am Verluste vereinbart, so gilt diese Vereinbarung für beides.3 Die Verabredung, dass ein Gesellschafter, der zu dem gemeinsamen Zwecke Arbeit beizutragen hat, Anteil am Gewinne, nicht aber am Verluste haben soll, ist zulässig.

*[... 7 weitere Artikel ausgelassen ...]*

**art_541**
Art. 5411 Der von der Geschäftsführung ausgeschlossene Gesellschafter hat das Recht, sich persönlich von dem Gange der Gesellschaftsangelegenheiten zu unterrichten, von den Geschäftsbüchern und Papieren der Gesellschaft Einsicht zu nehmen und für sich eine Übersicht über den Stand des gemeinschaftlichen Vermögens anzufertigen.2 Eine entgegenstehende Vereinbarung ist nichtig.

**art_542**
Art. 5421 Ein Gesellschafter kann ohne die Einwilligung der übrigen Gesellschafter keinen Dritten in die Gesellschaft aufnehmen.2 Wenn ein Gesellschafter einseitig einen Dritten an seinem Anteile beteiligt oder seinen Anteil an ihn abtritt, so wird dieser Dritte dadurch nicht zum Gesellschafter der übrigen und erhält insbesondere nicht das Recht, von den Gesellschaftsangelegenheiten Einsicht zu nehmen.

**art_543**
Art. 5431 Wenn ein Gesellschafter zwar für Rechnung der Gesellschaft, aber in eigenem Namen mit einem Dritten Geschäfte abschliesst, so wird er allein dem Dritten gegenüber berechtigt und verpflichtet.2 Wenn ein Gesellschafter im Namen der Gesellschaft oder sämtlicher Gesellschafter mit einem Dritten Geschäfte abschliesst, so werden die übrigen Gesellschafter dem Dritten gegenüber nur insoweit berechtigt und verpflichtet, als es die Bestimmungen über die Stellvertretung mit sich bringen.3 Eine Ermächtigung des einzelnen Gesellschafters, die Gesellschaft oder sämtliche Gesellschafter Dritten gegenüber zu vertreten, wird vermutet, sobald ihm die Geschäftsführung überlassen ist.

**art_544 ⬅ ZITIERT**
Art. 5441 Sachen, dingliche Rechte oder Forderungen, die an die Gesellschaft übertragen oder für sie erworben sind, gehören den Gesellschaftern gemeinschaftlich nach Massgabe des Gesellschaftsvertrages.2 Die Gläubiger eines Gesellschafters können, wo aus dem Gesellschaftsvertrage nichts anderes hervorgeht, zu ihrer Befriedigung nur den Liquidationsanteil ihres Schuldners in Anspruch nehmen.3 Haben die Gesellschafter gemeinschaftlich oder durch Stellvertretung einem Dritten gegenüber Verpflichtungen eingegangen, so haften sie ihm solidarisch, unter Vorbehalt anderer Vereinbarung.

**art_545**
Art. 5451 Die Gesellschaft wird aufgelöst:1. wenn der Zweck, zu welchem sie abgeschlossen wurde, erreicht oder wenn dessen Erreichung unmöglich geworden ist;2. wenn ein Gesellschafter stirbt und für diesen Fall nicht schon vorher vereinbart worden ist, dass die Gesellschaft mit den Erben fortbestehen soll;3.
		 Fassung gemäss Anhang Ziff. 10 des BG vom 19. Dez. 2008 (Erwachsenenschutz, Personenrecht und Kindesrecht), in Kraft seit 1. Jan. 2013 (AS 2011 725; BBl 2006 7001).
	 wenn der Liquidationsanteil eines Gesellschafters zur Zwangsverwertung gelangt oder ein Gesellschafter in Konkurs fällt oder unter umfassende Beistandschaft gestellt wird;4. durch gegenseitige Übereinkunft;5. durch Ablauf der Zeit, auf deren Dauer die Gesellschaft eingegangen worden ist;6. durch Kündigung von seiten eines Gesellschafters, wenn eine solche im Gesellschaftsvertrage vorbehalten oder wenn die Gesellschaft auf unbestimmte Dauer oder auf Lebenszeit eines Gesellschafters eingegangen worden ist;7. durch Urteil des Gerichts
		 Ausdruck gemäss Ziff. I 2 des BG vom 17. März 2017 (Handelsregisterrecht), in Kraft seit 1. Jan. 2021 (AS 2020 957; BBl 2015 3617). Diese Änd. wurde in den in der AS genannten Bestimmungen vorgenommen.
	 im Falle der Auflösung aus einem wichtigen Grund.2 Aus wichtigen Gründen kann die Auflösung der Gesellschaft vor Ablauf der Vertragsdauer oder, wenn sie auf unbestimmte Dauer abgeschlossen worden ist, ohne vorherige Aufkündigung verlangt werden.

**art_546**
Art. 5461 Ist die Gesellschaft auf unbestimmte Dauer oder auf Lebenszeit eines Gesellschafters geschlossen worden, so kann jeder Gesellschafter den Vertrag auf sechs Monate kündigen.2 Die Kündigung soll jedoch in guten Treuen und nicht zur Unzeit geschehen und darf, wenn jährliche Rechnungsabschlüsse vorgesehen sind, nur auf das Ende eines Geschäftsjahres erfolgen.3 Wird eine Gesellschaft nach Ablauf der Zeit, für die sie eingegangen worden ist, stillschweigend fortgesetzt, so gilt sie als auf unbestimmte Zeit erneuert.

**art_547**
Art. 5471 Wird die Gesellschaft in anderer Weise als durch Kündigung aufgelöst, so gilt die Befugnis eines Gesellschafters zur Geschäftsführung zu seinen Gunsten gleichwohl als fortbestehend, bis er von der Auflösung Kenntnis hat oder bei schuldiger Sorgfalt haben sollte.2 Wird die Gesellschaft durch den Tod eines Gesellschafters aufgelöst, so hat der Erbe des verstorbenen Gesellschafters den andern den Todesfall unverzüglich anzuzeigen und die von seinem Erblasser zu besorgenden Geschäfte in guten Treuen fortzusetzen, bis anderweitige Fürsorge getroffen ist.3 Die andern Gesellschafter haben in gleicher Weise die Geschäfte einstweilen weiter zu führen.

*[... 4 weitere Artikel bis Ende des Abschnitts ...]*

#### Zweiter Abschnitt: Schutz vor missbräuchlichen Mietzinsen und andern missbräuchlichen Forderungen des Vermieters bei der Miete von Wohn- und Geschäftsräumen

**art_269 ⬅ ZITIERT**
Art. 269Mietzinse sind missbräuchlich, wenn damit ein übersetzter Ertrag aus der Mietsache erzielt wird oder wenn sie auf einem offensichtlich übersetzten Kaufpreis beruhen.

**art_269_a**
Art. 269aMietzinse sind in der Regel nicht missbräuchlich, wenn sie insbesondere:a. im Rahmen der orts- oder quartierüblichen Mietzinse liegen;b. durch Kostensteigerungen oder Mehrleistungen des Vermieters begründet sind;c. bei neueren Bauten im Rahmen der kostendeckenden Bruttorendite liegen;d. lediglich dem Ausgleich einer Mietzinsverbilligung dienen, die zuvor durch Umlagerung marktüblicher Finanzierungskosten gewahrt wurde, und in einem dem Mieter im Voraus bekanntgegebenen Zahlungsplan festgelegt sind;e. lediglich die Teuerung auf dem risikotragenden Kapital ausgleichen;f. das Ausmass nicht überschreiten, das Vermieter- und Mieterverbände oder Organisationen, die ähnliche Interessen wahrnehmen, in ihren Rahmenverträgen empfehlen.

**art_269_b**
Art. 269bDie Vereinbarung, dass der Mietzins einem Index folgt, ist nur gültig, wenn der Mietvertrag für mindestens fünf Jahre abgeschlossen und als Index der Landesindex der Konsumentenpreise vorgesehen wird.

**art_269_c**
Art. 269cDie Vereinbarung, dass sich der Mietzins periodisch um einen bestimmten Betrag erhöht, ist nur gültig, wenn:a. der Mietvertrag für mindestens drei Jahre abgeschlossen wird;b. der Mietzins höchstens einmal jährlich erhöht wird; undc. der Betrag der Erhöhung in Franken festgelegt wird.

**art_269_d ⬅ ZITIERT**
Art. 269d1 Der Vermieter kann den Mietzins jederzeit auf den nächstmöglichen Kündigungstermin erhöhen. Er muss dem Mieter die Mietzinserhöhung mindestens zehn Tage vor Beginn der Kündigungsfrist auf einem vom Kanton genehmigten Formular mitteilen und begründen.2 Die Mietzinserhöhung ist nichtig, wenn der Vermieter:a. sie nicht mit dem vorgeschriebenen Formular mitteilt;b. sie nicht begründet;c. mit der Mitteilung die Kündigung androht oder ausspricht.3 Die Absätze 1 und 2 gelten auch, wenn der Vermieter beabsichtigt, sonstwie den Mietvertrag einseitig zu Lasten des Mieters zu ändern, namentlich seine bisherigen Leistungen zu vermindern oder neue Nebenkosten einzuführen.4 Für die Mitteilung einer Mietzinserhöhung und anderer einseitiger Vertragsänderungen genügt eine auf mechanischem Weg nachgebildete Unterschrift auf dem vorgeschriebenen Formular.
		 Eingefügt durch Ziff. I des BG vom 29. Sept. 2023 (Mietrecht: Formvorschriften), in Kraft seit 1. Okt. 2025  (AS 2025 197; BBl 2022 2100, 2624).
	5 Für die Mitteilung von Mietzinserhöhungen, die in einer Vereinbarung nach Artikel 269c vorgesehen sind, genügt die schriftliche Form.
		 Eingefügt durch Ziff. I des BG vom 29. Sept. 2023 (Mietrecht: Formvorschriften), in Kraft seit 1. Okt. 2025  (AS 2025 197; BBl 2022 2100, 2624).

**art_270**
Art. 2701 Der Mieter kann den Anfangsmietzins innert 30 Tagen nach Übernahme der Sache bei der Schlichtungsbehörde als missbräuchlich im Sinne der Artikel 269 und 269a anfechten und dessen Herabsetzung verlangen, wenn:a. er sich wegen einer persönlichen oder familiären Notlage oder wegen der Verhältnisse auf dem örtlichen Markt für Wohn- und Geschäftsräume zum Vertragsabschluss gezwungen sah; oderb. der Vermieter den Anfangsmietzins gegenüber dem früheren Mietzins für dieselbe Sache erheblich erhöht hat.2 Im Falle von Wohnungsmangel können die Kantone für ihr Gebiet oder einen Teil davon die Verwendung des Formulars gemäss Artikel 269d beim Abschluss eines neuen Mietvertrags obligatorisch erklären.

**art_270_a**
Art. 270a1 Der Mieter kann den Mietzins als missbräuchlich anfechten und die Herabsetzung auf den nächstmöglichen Kündigungstermin verlangen, wenn er Grund zur Annahme hat, dass der Vermieter wegen einer wesentlichen Änderung der Berechnungsgrundlagen, vor allem wegen einer Kostensenkung, einen nach den Artikeln 269 und 269a übersetzten Ertrag aus der Mietsache erzielt.2 Der Mieter muss das Herabsetzungsbegehren schriftlich beim Vermieter stellen; dieser muss innert 30 Tagen Stellung nehmen. Entspricht der Vermieter dem Begehren nicht oder nur teilweise oder antwortet er nicht fristgemäss, so kann der Mieter innert 30 Tagen die Schlichtungsbehörde anrufen.3 Absatz 2 ist nicht anwendbar, wenn der Mieter gleichzeitig mit der Anfechtung einer Mietzinserhöhung ein Herabsetzungsbegehren stellt.

**art_270_b**
Art. 270b1 Der Mieter kann eine Mietzinserhöhung innert 30 Tagen, nachdem sie ihm mitgeteilt worden ist, bei der Schlichtungsbehörde als missbräuchlich im Sinne der Artikel 269 und 269a anfechten.2 Absatz 1 gilt auch, wenn der Vermieter sonstwie den Mietvertrag einseitig zu Lasten des Mieters ändert, namentlich seine bisherigen Leistungen vermindert oder neue Nebenkosten einführt.

**art_270_c**
Art. 270cUnter Vorbehalt der Anfechtung des Anfangsmietzinses kann eine Partei vor der Schlichtungsbehörde nur geltend machen, dass die von der andern Partei verlangte Erhöhung oder Herabsetzung des Mietzinses durch keine entsprechende Änderung des Indexes gerechtfertigt sei.

**art_270_d**
Art. 270dUnter Vorbehalt der Anfechtung des Anfangsmietzinses kann der Mieter gestaffelte Mietzinse nicht anfechten.

**art_270_e**
Art. 270eDer bestehende Mietvertrag gilt unverändert weiter:a. während des Schlichtungsverfahrens, wenn zwischen den Parteien keine Einigung zustandekommt, undb. während des Gerichtsverfahrens, unter Vorbehalt vorsorglicher Massnahmen des Richters.

#### Erster Abschnitt: Die Solidarität

**art_143**
Art. 1431 Solidarität unter mehreren Schuldnern entsteht, wenn sie erklären, dass dem Gläubiger gegenüber jeder einzeln für die Erfüllung der ganzen Schuld haften wolle.2 Ohne solche Willenserklärung entsteht Solidarität nur in den vom Gesetze bestimmten Fällen.

**art_144 ⬅ ZITIERT**
Art. 1441 Der Gläubiger kann nach seiner Wahl von allen Solidarschuldnern je nur einen Teil oder das Ganze fordern.2 Sämtliche Schuldner bleiben so lange verpflichtet, bis die ganze Forderung getilgt ist.

**art_145**
Art. 1451 Ein Solidarschuldner kann dem Gläubiger nur solche Einreden entgegensetzen, die entweder aus seinem persönlichen Verhältnisse zum Gläubiger oder aus dem gemeinsamen Entstehungsgrunde oder Inhalte der solidarischen Verbindlichkeit hervorgehen.2 Jeder Solidarschuldner wird den andern gegenüber verantwortlich, wenn er diejenigen Einreden nicht geltend macht, die allen gemeinsam zustehen.

**art_146**
Art. 146Ein Solidarschuldner kann, soweit es nicht anders bestimmt ist, durch seine persönliche Handlung die Lage der andern nicht erschweren.

**art_147**
Art. 1471 Soweit ein Solidarschuldner durch Zahlung oder Verrechnung den Gläubiger befriedigt hat, sind auch die übrigen befreit.2 Wird ein Solidarschuldner ohne Befriedigung des Gläubigers befreit, so wirkt die Befreiung zugunsten der andern nur so weit, als die Umstände oder die Natur der Verbindlichkeit es rechtfertigen.

**art_148**
Art. 1481 Sofern sich aus dem Rechtsverhältnisse unter den Solidarschuldnern nicht etwas anderes ergibt, hat von der an den Gläubiger geleisteten Zahlung ein jeder einen gleichen Teil zu übernehmen.2 Bezahlt ein Solidarschuldner mehr als seinen Teil, so hat er für den Mehrbetrag Rückgriff auf seine Mitschuldner.3 Was von einem Mitschuldner nicht erhältlich ist, haben die übrigen gleichmässig zu tragen.

**art_149**
Art. 1491 Auf den rückgriffsberechtigten Solidarschuldner gehen in demselben Masse, als er den Gläubiger befriedigt hat, dessen Rechte über.2 Der Gläubiger ist dafür verantwortlich, dass er die rechtliche Lage des einen Solidarschuldners nicht zum Schaden der übrigen besser stelle.

**art_150**
Art. 1501 Solidarität unter mehreren Gläubigern entsteht, wenn der Schuldner erklärt, jeden einzelnen auf die ganze Forderung berechtigen zu wollen sowie in den vom Gesetze bestimmten Fällen.2 Die Leistung an einen der Solidargläubiger befreit den Schuldner gegenüber allen.3 Der Schuldner hat die Wahl, an welchen Solidargläubiger er bezahlen will, solange er nicht von einem rechtlich belangt worden ist.


---

## Zu prüfende Fragen und System-Antworten


### CL-ZEV-03: Mein Nachbar und ich wollen unsere Solaranlagen zu einem ZEV zusammenschliessen, sind aber durch eine öffentliche Quartierstrasse getrennt. Unter welchen kumulativen Bedingungen im Energiegesetz gelten wir nicht automatisch als konzessionspflichtiger "Verteilnetzbetreiber" gemäss Stromversorgungsgesetz (StromVG)?

**Abgerufene Normen:** EnG Art. 17 Abs. 1, EnG Art. 17 Abs. 3, EnG Art. 18 Abs. 1, EnV Art. 14 Abs. 2, EnV Art. 14 Abs. 3, EnV Art. 15 Abs. 1

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Die rechtliche Einordnung eines Zusammenschlusses zum Eigenverbrauch (ZEV) und die Abgrenzung zum Verteilnetzbetrieb richten sich nach Art. 17 und 18 des Energiegesetzes (EnG) sowie Art. 14 und 15 der Energieverordnung (EnV). Gemss Art. 17 Abs. 1 EnG knnen Endverbraucher am Ort der Produktion den selbst produzierten Strom verbrauchen. Art. 14 Abs. 2 EnV przisiert, dass Grundstcke, die durch eine Strasse getrennt sind, als zusammenhngend gelten, sofern der Grundeigentmer der Strasse zustimmt und die Elektrizitt das Verteilnetz nicht in Anspruch nimmt (Art. 14 Abs. 3 EnV). Die Produktionsleistung muss zudem mindestens 10 % der Anschlussleistung des Zusammenschlusses betragen (Art. 15 Abs. 1 EnV).
UNTERSATZ (SUBSUMTION)
Fr den geplanten Zusammenschluss der Nachbarn ber eine ffentliche Strasse hinweg mssen folgende Bedingungen kumulativ erfllt sein: 1. Die gesamte installierte Solarleistung muss mindestens 10 % der gemeinsamen Anschlussleistung am Netzanschlusspunkt betragen (Erheblichkeitsschwelle). 2. Es muss eine explizite Zustimmung des Strasseneigentmers (Gemeinde oder Kanton) vorliegen, damit der rumliche Zusammenhang gewahrt bleibt. 3. Die Verbindung muss ber eine private Leitung erfolgen; eine Durchleitung durch das ffentliche Netz ist unzulssig. 4. Der Zusammenschluss muss gegenber dem Netzbetreiber ber einen einzigen Messpunkt auftreten und eine vertragliche Grundlage zwischen den Beteiligten besitzen.
RECHTSFOLGE (KONKLUSION)
Sind alle Bedingungen gemss EnG und EnV erfllt, gelten die Beteiligten gegenber dem Netzbetreiber als ein einziger Endverbraucher (Art. 18 Abs. 1 EnG). Sie werden folglich nicht als konzessionspflichtige Verteilnetzbetreiber im Sinne des Stromversorgungsgesetzes (StromVG) eingestuft und unterliegen nicht den entsprechenden regulierungstechnischen Pflichten, obschon sie intern Versorgungsaufgaben wahrnehmen.
SCHRANKEN
Art. 14 Abs. 2 EnV – Zustimmung des Strasseneigentmers ist konstitutiv fr den Status als ZEV. – in_kraft
Art. 14 Abs. 3 EnV – Absolutes Verbot der Inanspruchnahme des ffentlichen Verteilnetzes fr die interne ZEV-Versorgung. – in_kraft
Art. 17 Abs. 3 EnG – Mieter haben ein Opt-out-Recht und knnen die Grundversorgung durch den Netzbetreiber verlangen. – in_kraft
Art. 15 Abs. 1 EnV – Quantitative Schranke: Mindestproduktionsleistung von 10% der Anschlussleistung. – in_kraft

---


### CL-ZEV-04: Wer haftet rechtlich gegenüber dem lokalen Elektrizitätswerk, wenn der ZEV-Verwalter (unser Hauptmieter) die externe Stromrechnung nicht bezahlt – alle Untermieter solidarisch gemäss OR oder nur der Verwalter gemäss StromVG?

**Abgerufene Normen:** EnG Art. 18 Abs. 1, OR Art. 530 Abs. 1, OR Art. 544 Abs. 3, EnV Art. 16 Abs. 4 Bst. a, OR Art. 144 Abs. 1, EnG Art. 17 Abs. 3, EnV Art. 14 Abs. 1, EnV Art. 14 Abs. 2, EnV Art. 16 Abs. 5 Bst. b

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Gemäss Art. 18 Abs. 1 EnG tritt ein Zusammenschluss zum Eigenverbrauch (ZEV) gegenüber dem Netzbetreiber als eine einzige Endverbraucherin auf. Ein ZEV ist rechtlich als einfache Gesellschaft im Sinne von Art. 530 Abs. 1 OR zu qualifizieren, da er eine vertragsmässige Verbindung zur Erreichung eines gemeinsamen Zwecks darstellt. Für Verpflichtungen, die der Vertreter eines solchen Zusammenschlusses (Verwalter gemäss Art. 16 Abs. 4 lit. a EnV) gegenüber Dritten eingeht, haften alle Mitglieder des Zusammenschlusses gemäss Art. 544 Abs. 3 OR solidarisch.
UNTERSATZ (SUBSUMTION)
Im vorliegenden Sachverhalt bilden der Hauptmieter (als ZEV-Verwalter) und die Untermieter einen ZEV. Dieser ZEV tritt gegenüber dem lokalen Elektrizitätswerk als einheitlicher Vertragspartner auf. Die externe Stromrechnung ist eine Verbindlichkeit, die der Verwalter im Namen des gesamten Zusammenschlusses eingegangen ist. Da der ZEV keine eigene Rechtspersönlichkeit besitzt, greifen die Bestimmungen des Obligationenrechts zur einfachen Gesellschaft. Die Untermieter sind als Mitglieder des ZEV Gesellschafter dieser einfachen Gesellschaft. Durch die Vertretungshandlung des Verwalters werden somit alle Teilnehmer (Untermieter) gegenüber dem externen Gläubiger (Elektrizitätswerk) verpflichtet.
RECHTSFOLGE (KONKLUSION)
Die Untermieter haften gegenüber dem Elektrizitätswerk solidarisch für die gesamte unbezahlte Stromrechnung. Das Elektrizitätswerk ist gemäss Art. 144 Abs. 1 OR berechtigt, die gesamte Forderung nach seiner Wahl von jedem einzelnen Untermieter einzufordern. Eine Haftungsbeschränkung nur auf den Verwalter gemäss StromVG ist gesetzlich nicht vorgesehen.
SCHRANKEN
Art. 17 Abs. 3 EnG – Mieter können die Teilnahme am ZEV verweigern (Opt-out), wodurch sie nicht Teil der haftenden Einheit werden. – in_kraft
Art. 14 Abs. 1 & 2 EnV – Die solidarische Haftungsgemeinschaft ist räumlich auf das Grundstück der Produktion und unmittelbar angrenzende Grundstücke begrenzt. – in_kraft
Art. 16 Abs. 5 lit. b EnV – Bei schweren Pflichtverletzungen des Verwalters (z.B. Nichtzahlung trotz Mieterzahlung) besteht ein Recht zum vorzeitigen Austritt aus dem ZEV. – in_kraft

---


### CL-ZEV-05: Darf der ZEV-Verwalter den internen Solarstrompreis frei an die gestiegenen Marktpreise anpassen, oder wie interagieren die Preisobergrenzen der EnV exakt mit dem mietrechtlichen Verbot missbräuchlicher Mietzinse?

**Abgerufene Normen:** EnV Art. 16 Abs. 3, EnV Art. 16 Abs. 2, OR Art. 257b, OR Art. 269, OR Art. 269d, EnG Art. 17 Abs. 4, EnV Art. 15 Abs. 1

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Die Preisgestaltung innerhalb eines Zusammenschlusses zum Eigenverbrauch (ZEV) richtet sich nach Art. 16 EnV. Die Kosten für intern produzierte Elektrizität dürfen die Kosten für das externe Standardstromprodukt des Netzbetreibers nicht überschreiten (Art. 16 Abs. 3 EnV). Sind die internen Gestehungskosten (Kapitalkosten, Betrieb, Unterhalt gemäss Art. 16 Abs. 2 EnV) tiefer als der externe Preis, darf der Vermieter höchstens die Hälfte der erzielten Einsparung zusätzlich in Rechnung stellen (Art. 16 Abs. 3 EnV). Mietrechtlich gilt gemäss Art. 257b OR das Prinzip der tatsächlichen Aufwendungen für Nebenkosten, wobei Art. 16 EnV als Lex Specialis eine Gewinnmarge zulässt.
UNTERSATZ (SUBSUMTION)
Bei steigenden Marktpreisen erhöht sich der Benchmark-Deckel (externes Standardstromprodukt) gemäss Art. 16 Abs. 3 EnV. Da die Kapitalkosten der internen PV-Anlage weitgehend fix bleiben, vergrössert sich die Differenz zwischen Gestehungskosten und Marktpreis. Der ZEV-Verwalter kann den internen Preis erhöhen, um die gesetzlich erlaubte 50 %-Beteiligung an dieser Einsparung zu realisieren. Eine freie Anpassung allein aufgrund der Marktentwicklung ist jedoch unzulässig, da der Preis stets durch die kumulative Obergrenze aus (Eigenkosten + halbe Einsparung) sowie den externen Preis gedeckelt bleibt. Sofern diese Grenzen gewahrt sind, ist der Preis im Sinne von Art. 269 OR nicht missbräuchlich.
RECHTSFOLGE (KONKLUSION)
Der ZEV-Verwalter darf den Solarstrompreis an gestiegene Marktpreise anpassen, sofern die Erhöhung die Obergrenzen von Art. 16 Abs. 3 EnV (externer Benchmark und 50 %-Gewinnteilung) nicht überschreitet. Die Anpassung muss zwingend unter Einhaltung der mietrechtlichen Formvorschriften gemäss Art. 269d OR (amtliches Formular) mitgeteilt werden.
SCHRANKEN
Art. 17 Abs. 4 EnG – Kosten für die Einführung des ZEV (Infrastruktur) dürfen nicht auf die Mieter überwälzt werden. – in_kraft
Art. 15 Abs. 1 EnV – Die PV-Produktionsleistung muss mindestens 10 % der Anschlussleistung des ZEV betragen. – in_kraft
Art. 269d OR – Preisanpassungen erfordern die Verwendung des kantonal genehmigten Formulars und eine Begründung. – in_kraft

---
