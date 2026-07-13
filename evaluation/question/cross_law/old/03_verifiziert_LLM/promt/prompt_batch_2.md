# Verifikation Batch 2: ZEV-Mietrecht (EnG + EnV + OR + VMWG + StromVG)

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

**art_14**
Art. 14
		 Fassung gemäss Ziff. I der V vom 23. Nov. 2022, in Kraft seit 1. Jan. 2023  (AS 2022 783).
	Ort der Produktion1 Als Ort der Produktion gilt das Grundstück, auf dem die Produktionsanlage liegt.2 Der Ort der Produktion kann weitere Grundstücke umfassen, sofern die selber produzierte Elektrizität auch auf diesen Grundstücken ohne Inanspruchnahme des Verteilnetzes verbraucht werden kann.3 Auf der Spannungsebene unter 1 kV können die Anschlussleitung und die lokale elektrische Infrastruktur beim Netzanschlusspunkt für den Eigenverbrauch genutzt werden.
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 702).

**art_15**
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

**art_18 ⬅ ZITIERT**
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

*[... 7 weitere Artikel ausgelassen ...]*

**art_256_a**
Art. 256a1 Ist bei Beendigung des vorangegangenen Mietverhältnisses ein Rückgabeprotokoll erstellt worden, so muss der Vermieter es dem neuen Mieter auf dessen Verlangen bei der Übergabe der Sache zur Einsicht vorlegen.2 Ebenso kann der Mieter verlangen, dass ihm die Höhe des Mietzinses des vorangegangenen Mietverhältnisses mitgeteilt wird.

**art_256_b**
Art. 256bDer Vermieter trägt die mit der Sache verbundenen Lasten und öffentlichen Abgaben.

**art_257**
Art. 257Der Mietzins ist das Entgelt, das der Mieter dem Vermieter für die Überlassung der Sache schuldet.

**art_257_a ⬅ ZITIERT**
Art. 257a1 Die Nebenkosten sind das Entgelt für die Leistungen des Vermieters oder eines Dritten, die mit dem Gebrauch der Sache zusammenhängen.2 Der Mieter muss die Nebenkosten nur bezahlen, wenn er dies mit dem Vermieter besonders vereinbart hat.

**art_257_b**
Art. 257b1 Bei Wohn- und Geschäftsräumen sind die Nebenkosten die tatsächlichen Aufwendungen des Vermieters für Leistungen, die mit dem Gebrauch zusammenhängen, wie Heizungs-, Warmwasser- und ähnliche Betriebskosten, sowie für öffentliche Abgaben, die sich aus dem Gebrauch der Sache ergeben.2 Der Vermieter muss dem Mieter auf Verlangen Einsicht in die Belege gewähren.

**art_257_c**
Art. 257cDer Mieter muss den Mietzins und allenfalls die Nebenkosten am Ende jedes Monats, spätestens aber am Ende der Mietzeit bezahlen, wenn kein anderer Zeitpunkt vereinbart oder ortsüblich ist.

**art_257_d**
Art. 257d1 Ist der Mieter nach der Übernahme der Sache mit der Zahlung fälliger Mietzinse oder Nebenkosten im Rückstand, so kann ihm der Vermieter schriftlich eine Zahlungsfrist setzen und ihm androhen, dass bei unbenütztem Ablauf der Frist das Mietverhältnis gekündigt werde. Diese Frist beträgt mindestens zehn Tage, bei Wohn- und Geschäftsräumen mindestens 30 Tage.2 Bezahlt der Mieter innert der gesetzten Frist nicht, so kann der Vermieter fristlos, bei Wohn- und Geschäftsräumen mit einer Frist von mindestens 30 Tagen auf Ende eines Monats kündigen.

*[... 44 weitere Artikel bis Ende des Abschnitts ...]*


### StromVG (SR 734.7)

#### 2. Abschnitt: Netzzugang und Netznutzungsentgelt

**art_13 ⬅ ZITIERT**
Art. 13Netzzugang1 Die Netzbetreiber sind verpflichtet, Dritten diskriminierungsfrei den Netzzugang zu gewähren.2 Der Netzzugang kann mit schriftlicher Begründung innert zehn Arbeitstagen seit Eingang des Gesuchs verweigert werden, wenn der Netzbetreiber nachweist, dass:a. der sichere Betrieb des Netzes gefährdet würde;b. keine freie Kapazität vorhanden ist;c. bei grenzüberschreitender Netznutzung vom ausländischen Staat kein Gegenrecht gewährt wird; oderd. eine Ausnahme nach Artikel 17 Absatz 6 vorliegt.3 …
		 Aufgehoben durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, mit Wirkung seit 1. Jan. 2025 (AS 2024 679;  BBl 2021 1666).

**art_14**
Art. 14Netznutzungsentgelt und Netznutzungstarife
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	1 Das Netznutzungsentgelt darf die anrechenbaren Kosten sowie die Abgaben und Leistungen an Gemeinwesen nicht übersteigen. Deckungsdifferenzen sind zeitnah auszugleichen.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	2 Das Netznutzungsentgelt ist von den Endverbrauchern je Ausspeisepunkt zu entrichten.3 Es wird auf der Basis der Netznutzungstarife erhoben. Diese sind für ein Jahr fest und von den Netzbetreibern gemäss den folgenden Grundsätzen festzulegen:
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	a.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	 Sie müssen nachvollziehbare Strukturen aufweisen und die von den Endverbrauchern verursachten Kosten widerspiegeln.b. Sie müssen unabhängig von der Distanz zwischen Ein- und Ausspeisepunkt sein.c.
		 Fassung gemäss Anhang Ziff. II 9 des Energiegesetzes vom 30. Sept. 2016, in Kraft seit 1. Jan. 2018 (AS 2017 6839; BBl 2013 7561).
	 Sie müssen sich am Bezugsprofil orientieren und im Netz eines Netzbetreibers pro Spannungsebene und Kundengruppe einheitlich sein.d.
		 Aufgehoben durch Ziff. I des BG vom 12. Dez. 2014, mit Wirkung seit 1. Juni 2015  (AS 2015 1309; BBl 2014 3967 3977).
	 …e.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	 Sie müssen den Zielen einer effizienten Netzinfrastruktur und Elektrizitätsverwendung Rechnung tragen und Anreize für einen stabilen und sicheren Netzbetrieb setzen.3bis Kosten, die die Netzbetreiber individuell in Rechnung stellen, dürfen bei der Festlegung der Netznutzungstarife nicht berücksichtigt werden.
		 Eingefügt durch Ziff. I des BG vom 12. Dez. 2014 (AS 2015 1309; BBl 2014 3967 3977). Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	4 Die Kantone treffen die geeigneten Massnahmen zur Angleichung unverhältnismässiger Unterschiede der Netznutzungstarife in ihrem Gebiet. Falls diese Massnahmen nicht ausreichen, trifft der Bundesrat andere geeignete Massnahmen. Er kann insbesondere einen Ausgleichsfonds mit obligatorischer Beteiligung aller Netzbetreiber anordnen. Die Effizienz des Netzbetriebs muss gewahrt bleiben. Bei Zusammenschlüssen von Netzbetreibern besteht eine Übergangsfrist von fünf Jahren ab dem Zusammenschluss.5 Die im Zusammenhang mit geltenden Wasserrechtsverleihungen (Konzessionsverträge) vereinbarten Leistungen, insbesondere die Energielieferungen, werden durch die Bestimmungen über das Netznutzungsentgelt nicht berührt.

**art_14_bis**
Art. 14bis 
		 Eingefügt durch Ziff. I der BG vom 20. Dez. 2024 (Dringliche Überbrückungshilfen für Eisen-, Stahl- und Aluminiumproduzenten von strategischer Bedeutung), in Kraft vom  1. Jan. 2025 bis zum 31. Dez. 2028 (AS 2024 787; BBl 2024 710).
	Überbrückungshilfen für Eisen-, Stahl- und Aluminiumproduzenten von strategischer Bedeutung1 Für Unternehmen, die mindestens seit dem Jahr 2023 Eisen-, Stahl- oder Aluminium mit einer Jahresproduktion von mindestens 20’000 Tonnen Metall aus mehrheitlich rezykliertem Material herstellen oder verarbeiten, können die Netznutzungsentgelte des Übertragungsnetzes und der Verteilnetze, mit Ausnahme der Anteile der Stromreserve und des Netzzuschlags, während vier Jahren reduziert werden, wenn:a.  sie ihren Sitz in der Schweiz haben;b.  ihre Elektrizitätskosten mindestens 5 Prozent der Bruttowertschöpfung ausmachen;c.  sie am Emissionshandelssystem der Schweiz teilnehmen.2 Von der Reduktion ausgeschlossen sind Unternehmen, die im letzten abgeschlossenen Geschäftsjahr ein positives Jahresergebnis ausweisen.3 Für die Gewährung der Reduktion müssen folgende Auflagen erfüllt werden:a.  Erhaltung des Produktionsstandorts, die anhand eines Geschäftsplans aufgezeigt wird;b.  Erarbeitung eines Netto-Null- Fahrplans nach Artikel 5 Absatz 2 des Bundesgesetzes vom 30. September 2022
		  SR 814.310
	 über die Ziele im Klimaschutz, die Innovation und die Stärkung der Energiesicherheit;c.  Verzicht auf die Beschlussfassung über oder die Auszahlung von Dividenden und Tantiemen für die Jahre 2025–2028;d.  Verzicht auf die Beschlussfassung über oder Auszahlung von Sondervergütungen und variablen Vergütungen für die Mitglieder der Geschäftsleitung und des Verwaltungsrats für die Jahre 2025–2028;e.  Verzicht auf andere Mittelabflüsse wie die Gewährung von Darlehen an die und die Rückzahlung von Darlehen der Eigentümerinnen und Eigentümer oder der nahestehenden Personen für die Jahre 2025–2028;f.  Sicherheiten für den Fall der Nichterfüllung der Auflagen.4 Die Reduktion kann nur erfolgen, wenn der Standortkanton Finanzhilfen zur Unterstützung von Unternehmen nach Absatz 1 gewährt. Die Finanzhilfen betragen mindestens die Hälfte der jeweiligen Reduktion.5 Die Reduktion beträgt:a.  50 Prozent im ersten Jahr;b.  37,5 Prozent im zweiten Jahr;c.  25 Prozent im dritten Jahr;d.  12,5 Prozent im vierten Jahr.6 Die Reduktion wird auf Gesuch hin gewährt. Das Gesuch ist bis spätestens 31. Mai 2025 beim Eidgenössischen Departement für Umwelt, Verkehr, Energie und Kommunikation (UVEK) einzureichen.7 Unternehmen, denen eine Reduktion gewährt worden ist, haben gegenüber dem UVEK jährlich den Nachweis der Einhaltung der Auflagen zu erbringen. Kann der Nachweis nicht erbracht werden, ist der Betrag, um den das Netznutzungsentgelt reduziert wurde, vollständig zurückzuerstatten.8 Der Bundesrat kann weitere Kriterien festlegen. Er regelt die Einzelheiten, insbesondere:a.  Transparenzauflagen;b.  Rückzahlungsmodalitäten und Gewinnbeteiligung;c.  Sicherheiten;d.  Datenbearbeitung und Auskunftspflicht.9 Die durch die Reduktion entgangenen Netznutzungsentgelte gelten als anrechenbare Kosten des Übertragungsnetzes. Der Bundesrat regelt die Einzelheiten.

**art_14_a**
Art. 14a
		 Eingefügt durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025, Abs. 4, 5 Bst. a und 6 seit  1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	Speicher, Bahnstromnetz und weitere Anlagen als Spezialfälle beim Netznutzungsentgelt und beim Elektrizitätsbezug1 Es ist kein Netznutzungsentgelt geschuldet für:a. Kraftwerke bei den folgenden Elektrizitätsbezügen:1. Eigenbedarf eines Kraftwerks,2. Antrieb von Pumpen bei Pumpspeicherkraftwerken;b. Speicher ohne Endverbrauch.2 Das mit der Frequenz von 16,7 Hz betriebene Netz der Eisenbahnunternehmen (Bahnstromnetz) gilt beim Elektrizitätsbezug aus dem 50‑Hz-Netz als Endverbraucher.3 Beim Bahnstromnetz ist analog zu Absatz 1 kein Netznutzungsentgelt geschuldet, wenn Elektrizität bezogen wird:a. für den Eigenbedarf eines Kraftwerks;b. für den Antrieb von Pumpen in Pumpspeicherkraftwerken und die anschliessend erzeugte Elektrizitätsmenge wieder in das 50‑Hz-Netz zurückgespeist wird; oderc. aus Effizienzgründen ersatzweise aus dem 50‑Hz-Netz anstatt aus einem Pumpspeicherkraftwerk selbst; vorausgesetzt ist, dass dadurch innerhalb des Pumpspeicherkraftwerks ein zeitgleiches Pumpen und Turbinieren vermieden wird.4 In den folgenden Fällen erstatten die Netzbetreiber den Betreibern der betreffenden Anlagen das Netznutzungsentgelt auf Antrag zurück, dies höchstens zum massgeblichen Tarif im Zeitpunkt des Bezugs aus dem Netz:a. bei Speichern mit Endverbrauch: Rückerstattung für die Elektrizitätsmenge, die nach dem Bezug aus dem Netz und nach der Speicherung zurückgespeist wird;b. bei Anlagen zur Umwandlung von Elektrizität in Wasserstoff oder synthetische Gase oder Brennstoffe: Rückerstattung für die Elektrizitätsmenge, die nach einer Rückverstromung ins Netz zurückgespeist wird;c. bei Anlagen zur Umwandlung von Elektrizität in Wasserstoff, synthetische Gase, Brenn- oder Treibstoffe: Rückerstattung für die Elektrizitätsmenge, die für die Umwandlung in diese speicherbaren chemischen Substrate aus dem Netz bezogen wird; dieses Recht auf Rückerstattung ist auf Pilot- und Demonstrationsanlagen, die mit Elektrizität aus erneuerbaren Energien betrieben werden und insgesamt höchstens eine Leistung von 200 MW aufweisen, beschränkt.4bis Messungen, die für den Nachweis der Elektrizitätsmengen nach Absatz 4 Buchstabe a erforderlich sind, dürfen in Abweichung von Artikel 17a und Artikel 17abis mit beim Speicher bereits vorhandenen Messgeräten erfolgen. Der Bundesrat regelt die Anforderungen an diese Messgeräte und die Datenübermittlung an die Netzbetreiber.
		 Eingefügt durch Anhang Ziff. 5 des BG vom 26. Sept. 2025, in Kraft seit 1. April 2026  (AS 2026 99; BBl 2023 1602).
	5 Der Bundesrat kann:a. die Kosten für die Messungen, die zum Nachweis der Elektrizitätsmengen nach Absatz 4 erforderlich sind, den Betreibern der Anlagen auferlegen;b. weitere Einzelheiten des Zusammenspiels zwischen 50‑Hz- und 16,7‑Hz-Netz regeln.6 Er erlässt ausserdem die erforderliche Rückerstattungsregelung zu den Pilot- und Demonstrationsanlagen (Abs. 4 Bst. c) und befristet sie so, dass nur Anlagen darunterfallen, die am 31. Dezember 2034 bereits von der Rückerstattung profitieren.

**art_15**
Art. 15Anrechenbare Netzkosten1 Als anrechenbare Kosten gelten die Betriebs- und Kapitalkosten eines sicheren, leistungsfähigen und effizienten Netzes.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	2 Als Betriebskosten gelten die Kosten für die mit dem Betrieb der Netze direkt zusammenhängenden Leistungen. Dazu zählen insbesondere:a.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	 die Kosten für Systemdienstleistungen und die Energiereserve;b. die Kosten für den Unterhalt der Netze;c. die Entgelte für die Einräumung von Rechten und Dienstbarkeiten im Zusammenhang mit dem Netzbetrieb;d.
		 Eingefügt durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	 die Kosten für die Nutzung von Flexibilität.
		 Fassung gemäss Ziff. I 2 des BG vom 15. Dez. 2017 über den Um- und Ausbau der Stromnetze, in Kraft seit 1. Juni 2019 (AS 2019 1349; BBl 2016 3865).
	3 Die Kapitalkosten müssen auf der Basis der ursprünglichen Anschaffungs- beziehungsweise Herstellkosten der bestehenden Anlagen ermittelt werden. Als Kapitalkosten anrechenbar sind höchstens:a. die kalkulatorischen Abschreibungen;b.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	 die kalkulatorischen Zinsen auf den für den Betrieb der Netze notwendigen Vermögenswerten, einschliesslich eines angemessenen Betriebsgewinns.3bis Der Bundesrat regelt den Umgang mit Deckungsdifferenzen aus vergangenen Tarifperioden, namentlich ob und wie sie verzinst werden und in welchem Zeitraum sie auszugleichen sind. Weiter regelt er, unter welchen Bedingungen und in welchem Umfang folgende Kosten an die Betriebs- und Kapitalkosten anrechenbar und wie sie diesen zuzuordnen sind:
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	a.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	 die Kosten intelligenter Steuer- und Regelsysteme;b. die Kosten für notwendige Informationsmassnahmen, die der Netzbetreiber für genehmigungspflichtige Vorhaben nach Artikel 16 des Elektrizitätsgesetzes vom 24. Juni 1902
		 SR 734.0
	 projektspezifisch trifft;c. die Gebühren, die der Netzbetreiber nach Artikel 3a Absatz 2 des Elektrizitätsgesetzes entrichtet;d.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	 die Kosten innovativer Massnahmen für intelligente Netze mit bestimmten Funktionalitäten; diese Kosten sind nur ausnahmsweise anrechenbar.
		 Eingefügt durch Ziff. I 2 des BG vom 15. Dez. 2017 über den Um- und Ausbau der Stromnetze, in Kraft seit 1. Juni 2019 (AS 2019 1349; BBl 2016 3865).
	4 Der Bundesrat legt die Grundlagen fest zur:a. Berechnung der Betriebs- und Kapitalkosten;b. einheitlichen und verursachergerechten Überwälzung der Kosten sowie der Abgaben und Leistungen an Gemeinwesen. Dabei ist der Einspeisung von Elektrizität auf unteren Spannungsebenen Rechnung zu tragen.

**art_15_a**
Art. 15a
		 Eingefügt durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	Besondere Kosten des Übertragungsnetzes im Zusammenhang mit der Versorgungssicherheit1 Als anrechenbare Betriebskosten des Übertragungsnetzes gelten auch, soweit eine Kostendeckung durch andere Finanzierungsinstrumente nicht möglich ist:a. die Kosten der bezeichneten Stelle für die Erfassung und Weitergabe der Speicherseedaten (Art. 8c);b. die Kosten, die den Netzbetreibern, Erzeugern und Speicherbetreibern unmittelbar durch Massnahmen entstehen, die nach dem Landesversorgungsgesetz vom 17. Juni 2016
		 SR 531
	 zur Sicherstellung der Elektrizitätsversorgung notwendig sind.2 Das Bundesamt für wirtschaftliche Landesversorgung prüft vorab, ob die Voraussetzungen nach Absatz 1 Buchstabe b erfüllt sind. Es entscheidet nach Anhörung der ElCom, ob die Kosten als Übertragungsnetzkosten anrechenbar sind.3 Der Bundesrat regelt, wie die dem Übertragungsnetz zugeordneten Kosten auszuweisen sind und wie sie den Berechtigten von der nationalen Netzgesellschaft erstattet werden.

**art_15_b**
Art. 15b
		 Eingefügt durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	Erzeugungsbedingte Verstärkungen im Verteilnetz und von Anschlussleitungen1 Die Kosten für notwendige Netzverstärkungen im Zusammenhang mit Produktionsanlagen sind anrechenbare Netzkosten des Netzbetreibers.2 Lösen Anlagen zur Produktion von Elektrizität aus erneuerbaren Energien die Netzverstärkungen aus, sind die Kosten als Kosten des Übertragungsnetzes anrechenbar (Art. 15a) und werden von der nationalen Netzgesellschaft vergütet. Der Bundesrat kann Ober- und Untergrenzen vorsehen.3 Für solche Anlagen mit Anschluss an das Mittelspannungsnetz und höher erfolgt die Vergütung auf Antrag des Verteilnetzbetreibers und nach Bewilligung der ElCom.4 Für solche Anlagen mit Anschluss an das Niederspannungsnetz erhalten die Verteilnetzbetreiber auf Antrag eine pauschale Abgeltung für den generellen Bedarf an Netzverstärkungen, unabhängig von einer effektiven Realisierung.5 Die Kosten für notwendige Verstärkungen von Anschlussleitungen von der Parzellengrenze bis zum Netzanschlusspunkt sind ebenfalls als Kosten des Übertragungsnetzes (Art. 15a) anrechenbar, falls die Verstärkungen durch die Einspeisung von Elektrizität aus erneuerbaren Energien aus Produktionsanlagen mit einer Anschlussleistung über 50 kW ausgelöst werden. Der Bundesrat kann ein Maximum der anrechenbaren Kosten pro kW der Anlage festlegen. Verbleibende Verstärkungskosten sind durch den Produzenten zu tragen.6 Der Bundesrat regelt die Einzelheiten zu diesen Vorgaben und namentlich zur pauschalen Abgeltung. Für deren Bemessung orientiert er sich an den durchschnittlichen Netzverstärkungskosten je kW neu angeschlossener Anlageleistung. Er regelt ausserdem insbesondere:a. das Verfahren und den Modus für die Mittelerhebung und die Auszahlungen durch die Netzgesellschaft;b. Buchführungs- und Abschreibungsvorgaben zulasten der Verteilnetzbetreiber, um mehrfache Anrechnungen zu verhindern;c. die Informationspflichten der Verteilnetzbetreiber zu den realisierten Netzverstärkungen, deren Kosten und den angeschlossenen Anlagen.

**art_15_c**
Art. 15c
		 Urprünglich: Art. 15a. Eingefügt durch Ziff. I des BG vom 12. Dez. 2014, in Kraft seit 1. Juni 2015 (AS 2015 1309; BBl 2014 3967 3977).
	Individuell in Rechnung zu stellende Kosten1 Die nationale Netzgesellschaft stellt individuell in Rechnung:a. den Bilanzgruppen: die Kosten für Ausgleichsenergie;b. den Verteilnetzbetreibern und den direkt am Übertragungsnetz angeschlossenen Endverbrauchern: die Kosten, die sie für den Ausgleich von Wirkverlusten und im Zusammenhang mit Blindenergie verursacht haben.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
		
	2 Sie legt die Preise für die Ausgleichsenergie so fest, dass ein Anreiz besteht, gesamtschweizerisch Regelenergie und Regelleistung effizient einzusetzen, und dass Missbräuche verhindert werden. Die Preise für die Ausgleichsenergie orientieren sich an den Kosten für Regelenergie.3 Resultiert aus dem Verkauf von Ausgleichsenergie ein Gewinn, so ist er mit den Kosten der Systemdienstleistungen zu verrechnen.

**art_16**
Art. 16Kosten der Netznutzung durch grenzüberschreitende Lieferungen1 Das Entgelt für die grenzüberschreitende Nutzung des Übertragungsnetzes richtet sich nach den durch die tatsächliche Nutzung verursachten Kosten. Sie sind separat zu ermitteln und dürfen nicht den inländischen Endverbrauchern angelastet werden.2 Basis für die Berechnung der Kapitalkosten bilden die langfristigen durchschnittlichen Zusatzkosten der in Anspruch genommenen Netzkapazitäten (long run average incremental costs, LRAIC). Die kalkulatorischen Abschreibungen erfolgen linear über eine je nach Anlagekomponente spezifisch festgelegte Zeitdauer. Die für den Betrieb notwendigen Vermögenswerte werden zu einem angemessenen Zinssatz verzinst.3 Der Bundesrat kann die Abschreibungsdauer sowie den angemessenen Zinssatz festlegen und die betriebsnotwendigen Vermögenswerte bezeichnen.

**art_17**
Art. 17Netzzugang bei Engpässen im grenzüberschreitenden Übertragungsnetz1 Überschreitet die Nachfrage nach grenzüberschreitender Übertragungskapazität die verfügbare Kapazität, so kann die nationale Netzgesellschaft die verfügbare Kapazität nach marktorientierten Verfahren wie Auktionen zuteilen. Die ElCom kann das Verfahren regeln.2 Bei der Zuteilung von Kapazitäten im grenzüberschreitenden Übertragungsnetz haben Lieferungen aufgrund von internationalen Bezugs- und Lieferverträgen, die vor dem 31. Oktober 2002 abgeschlossen worden sind, Vorrang. Vorrang haben auch Lieferungen aus Grenzwasserkraftwerken, soweit die grenzüberschreitende Übertragung zur Sicherstellung der jeweiligen Hoheitsanteile nötig ist.
		 Fassung gemäss Ziff. I des BG vom 17. März 2017, in Kraft seit 1. Okt. 2017  (AS 2017 4999; BBl 2016 8313 8333).
	3 Die Nutzung zugeteilter Kapazität darf nur eingeschränkt werden, wenn die Sicherheit des Übertragungsnetzes gefährdet ist und die nationale Netzgesellschaft keine anderen zumutbaren und wirtschaftlich vertretbaren Massnahmen zum Ausgleich der Netzbelastung ergreifen kann.4 Wird zugeteilte Kapazität nicht in Anspruch genommen, so muss sie erneut nach marktorientierten Verfahren zugeteilt werden.5 Einnahmen aus marktorientierten Zuteilungsverfahren sind zu verwenden für:a. die Deckung von Kosten grenzüberschreitender Elektrizitätslieferungen, die nicht einzelnen Verursachern direkt angelastet werden, insbesondere für Kosten zur Gewährleistung der Verfügbarkeit der zugeteilten Kapazität;b. Aufwendungen für den Erhalt oder den Ausbau des Übertragungsnetzes;c. die Deckung der anrechenbaren Kosten des Übertragungsnetzes nach Artikel 15.6 Der Bundesrat kann zur Förderung des Ausbaus der Kapazitäten im grenzüberschreitenden Übertragungsnetz zeitlich befristete Ausnahmen beim Netzzugang und bei den anrechenbaren Netzkosten vorsehen.
		 Fassung gemäss Ziff. I 2 des BG vom 15. Dez. 2017 über den Um- und Ausbau der Stromnetze, in Kraft seit 1. Juni 2019 (AS 2019 1349; BBl 2016 3865).


---

## Zu prüfende Fragen und System-Antworten


### CL-ZEV-01: Darf mein Vermieter die Kosten für den neuen ZEV-Hauptzähler vollumfänglich auf meinen Stromtarif aufschlagen, oder gibt es über die Energieverordnung (EnV) hinaus zwingende mietrechtliche Schranken im Obligationenrecht (OR) bezüglich Nebenkosten und wertvermehrender Investitionen?

**Abgerufene Normen:** EnG Art. 17 Abs. 4, EnG Art. 18 Abs. 1, EnV Art. 16 Abs. 1, EnV Art. 16 Abs. 3, OR Art. 257a Abs. 2, VMWG Art. 14 Abs. 1, VMWG Art. 14 Abs. 3

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Gemäss Art. 17 Abs. 4 EnG müssen die mit der Einführung eines Zusammenschlusses zum Eigenverbrauch (ZEV) verbundenen Kosten von den Grundeigentümern getragen werden; eine Überwälzung auf die Mieter ist untersagt. Ergänzend definiert Art. 16 Abs. 1-3 EnV abschliessend die zulässigen Kostenkomponenten für den internen Stromtarif (Kapitalkosten der Produktion, Betrieb, Verwaltung, externe Energie) und legt eine Preisobergrenze fest, die dem Preis des externen Standardstromprodukts entspricht. Mietrechtlich setzt Art. 257a Abs. 2 OR für Nebenkosten eine ausdrückliche Vereinbarung voraus, während Art. 14 Abs. 1 und 3 VMWG festlegen, dass nur wertvermehrende Investitionen (Mehrleistungen), nicht aber reine Instandhaltungskosten, zu Mietzinserhöhungen berechtigen.
UNTERSATZ (SUBSUMTION)
Die Installation eines neuen ZEV-Hauptzählers ist eine notwendige technische Massnahme zur Etablierung des gemeinsamen Messpunktes gegenüber dem Netzbetreiber (Art. 18 Abs. 1 EnG). Da dieser Zähler die Grundvoraussetzung für die Existenz des ZEV bildet, fallen seine Anschaffungs- und Installationskosten unter die 'Einführungskosten' im Sinne von Art. 17 Abs. 4 EnG. Diese Kosten stellen eine Investition in die Infrastruktur dar und gehören nicht zu den in Art. 16 Abs. 1 EnV genannten laufenden Betriebs- oder Messkosten der internen Verbrauchsstellen. Eine Überwälzung über den Stromtarif würde zudem regelmässig die Preisobergrenze von Art. 16 Abs. 3 EnV verletzen, da der Mieter dadurch mehr bezahlen müsste als beim Direktbezug vom Netzbetreiber. Mietrechtlich ist der Hauptzähler zudem Teil der Basisinfrastruktur, deren Erneuerung als Instandhaltung (Art. 14 Abs. 3 VMWG) gilt und nicht als wertvermehrende Mehrleistung auf die Nebenkosten abgewälzt werden kann, sofern nicht eine explizite vertragliche Grundlage gemäss Art. 257a OR besteht, die jedoch durch das höherrangige Verbot in Art. 17 Abs. 4 EnG eingeschränkt wird.
RECHTSFOLGE (KONKLUSION)
Der Vermieter darf die Kosten für den neuen ZEV-Hauptzähler nicht auf den Stromtarif aufschlagen und auch nicht als Nebenkosten oder über eine Mietzinserhöhung verrechnen. Diese Kosten müssen zwingend von der Eigentümerschaft getragen werden.
SCHRANKEN
Art. 17 Abs. 4 EnG – Zwingendes Überwälzungsverbot von Einführungskosten auf die Mieterschaft. – in_kraft
Art. 16 Abs. 3 EnV – Preisdeckel: Der interne Tarif darf den Preis für Netzstrom (Standardprodukt) nicht überschreiten. – in_kraft
Art. 14 Abs. 3 VMWG – Kosten für den Ersatz (Instandhaltung) dürfen nicht als wertvermehrende Investition angerechnet werden. – in_kraft

---


### CL-ZEV-02: Wenn ich aus unserem ZEV austreten möchte, weil ich einen günstigeren Stromanbieter gefunden habe: Welche Kündigungsfristen haben rechtlichen Vorrang – die spezifischen Vorgaben der Energieverordnung oder meine ordentlichen Kündigungstermine gemäss Mietvertrag (OR)?

**Abgerufene Normen:** EnV Art. 16 Abs. 6, EnV Art. 16 Abs. 3, EnV Art. 18, EnG Art. 17 Abs. 3, StromVG Art. 13, VMWG Art. 6b

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Die Kündigung der Teilnahme an einem Zusammenschluss zum Eigenverbrauch (ZEV) richtet sich nach Art. 16 Abs. 6 der Energieverordnung (EnV). Demnach kann eine Mieterin oder ein Mieter die Teilnahme am ZEV unter Einhaltung einer Frist von drei Monaten auf ein beliebiges Ende eines Monats schriftlich und begründet kündigen, sofern ein gesetzlicher Austrittsgrund vorliegt. Diese spezialgesetzliche Regelung geht den allgemeinen mietrechtlichen Kündigungsterminen gemäss Obligationenrecht (OR) vor (Lex-specialis-Prinzip), da sie die technischen und administrativen Abläufe der Stromversorgung (Rückkehr in die Grundversorgung gemäss Art. 18 EnV) spezifisch regelt.
UNTERSATZ (SUBSUMTION)
Im vorliegenden Fall möchte ein Mieter aufgrund eines günstigeren Stromangebots aus dem ZEV austreten. Ein solcher Austritt ist gemäss Art. 17 Abs. 3 EnG und Art. 16 Abs. 3 EnV jedoch nur zulässig, wenn der Vermieter seine Pflichten verletzt, insbesondere wenn der Preis für den ZEV-Strom die Kosten des externen Standardstromprodukts des Netzbetreibers übersteigt. Liegt eine solche Pflichtverletzung vor, greift die spezialgesetzliche Kündigungsfrist von drei Monaten gemäss Art. 16 Abs. 6 EnV. Die ordentlichen Kündigungstermine des Mietvertrags für die Wohnung (z. B. quartalsweise) sind hier nicht anwendbar, da es sich um einen Wechsel des Versorgungsmodells innerhalb eines bestehenden Mietverhältnisses handelt und nicht um die Beendigung des Mietobjekts selbst.
RECHTSFOLGE (KONKLUSION)
Die Kündigungsfrist der Energieverordnung (3 Monate auf Monatsende) hat rechtlichen Vorrang vor den ordentlichen Kündigungsterminen des Mietvertrags. Ein Austritt aus dem ZEV ist jedoch nur möglich, wenn der Strompreis im ZEV höher ist als das Standardprodukt des lokalen Netzbetreibers oder eine andere Pflichtverletzung vorliegt. Ein freier Wechsel zu einem beliebigen Drittanbieter ist für Haushalte unter 100'000 kWh Jahresverbrauch gesetzlich ausgeschlossen; der Austritt führt zwingend in die Grundversorgung des lokalen Netzbetreibers.
SCHRANKEN
Art. 13 StromVG – Marktzutrittsschranke: Nur Endverbraucher mit > 100 MWh Jahresverbrauch haben freien Netzzugang und können den Anbieter frei wählen. – in_kraft
Art. 16 Abs. 3 EnV – Preisschranke: Ein Austrittsrecht wegen des Preises besteht nur, wenn der ZEV-Strom teurer ist als das lokale Standardprodukt. – in_kraft
Art. 6b VMWG – Mietrechtliche Einordnung: ZEV-Kosten gelten als Nebenkosten; Streitigkeiten können vor der Schlichtungsbehörde behandelt werden. – in_kraft

---
