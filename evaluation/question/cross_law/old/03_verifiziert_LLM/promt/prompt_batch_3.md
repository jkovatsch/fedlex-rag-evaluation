# Verifikation Batch 3: Netz-Komplex (StromVG + StromVV + VwVG + EleG + NIV + EnG)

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

**art_18**
Art. 18Aussenverhältnis und weitere Einzelheiten
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	1 Nach dem Zusammenschluss sind die Endverbraucherinnen und die Endverbraucher hinsichtlich des Elektrizitätsbezugs aus dem Netz gemeinsam wie eine einzige Endverbraucherin oder ein einziger Endverbraucher zu behandeln.
		 Fassung gemäss Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	2 Der Bundesrat kann Bestimmungen erlassen, insbesondere:a. zur Prävention von Missbräuchen gegenüber Mieterinnen und Mietern sowie Pächterinnen und Pächtern;b. zu den Bedingungen, unter denen Mieterinnen und Mieter sowie Pächterinnen und Pächter Ansprüche, die sie aufgrund des StromVG haben, geltend machen können;c. zu den Bedingungen und dem Messverfahren beim Einsatz von Elektrizitätsspeichern im Rahmen des Eigenverbrauchs.

**art_18_a**
Art. 18a
		 Eingefügt durch Ziff. I 1 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	Energieeinspeisung durch den Bund1 Der Bund darf Elektrizität und andere netzgebundene Energien, die er zur Deckung des Energiebedarfs seiner Verwaltungseinheiten produziert, zu Marktpreisen verkaufen, wenn er diese Energien nicht selbst verwenden kann.2 Das UVEK schränkt solche Verkäufe ein, falls sie die Marktpreise wesentlich beeinflussen würden.3 Der Bundesrat regelt die Verwendung der für die Energieproduktion ausgestellten Herkunftsnachweise und der Erträge, die aus dem Verkauf der Energie erzielt werden.


### NIV (SR 734.27)

#### 1. Kapitel: Allgemeine Bestimmungen

**art_1**
Art. 1Gegenstand und Geltungsbereich1 Diese Verordnung regelt die Voraussetzungen für das Arbeiten an elektrischen Niederspannungsinstallationen (elektrische Installationen) und die Kontrolle dieser Installationen.2 Sie gilt für elektrische Installationen, die:a. mit Starkstrom, höchstens jedoch mit 1000 V Wechselspannung oder 1500 V Gleichspannung, betrieben werden;b. mit Spannungen nach Buchstaben a gespeist, jedoch mit Hochspannung betrieben werden (Röntgen‑, Neon‑, Ionisations‑, Lackierungs‑, Viehhütinstallationen usw.).3 Für elektrische Installationen mit einer maximalen Betriebsspannung von 50 V Wechselspannung oder 120 V Gleichspannung und einem maximalen Betriebsstrom von 2 A gelten nur die allgemeinen Bestimmungen (Art. 1–5) dieser Verordnung. Können solche Installationen Personen oder Sachen gefährden, gilt die Verordnung im vollen Umfang.4 Können einzelne Bestimmungen dieser Verordnung nur unter ausserordentlichen Schwierigkeiten befolgt werden oder erweisen sie sich für die technische Entwicklung als hinderlich, so kann das Eidgenössische Departement für Umwelt, Verkehr, Energie und Kommunikation (UVEK
		 Ausdruck gemäss Ziff. I der V vom 23. Aug. 2017, in Kraft seit 1. Jan. 2018  (AS 2017 4981). Die Änd. wurde im ganzen Text berücksichtigt.
	) oder in weniger bedeutenden Fällen das Eidgenössische Starkstrominspektorat (Inspektorat) auf begründetes Gesuch hin Abweichungen bewilligen.5 Die Verordnung gilt nicht für:a. die elektrischen Anlagen nach Artikel 42 Absatz 1 der Eisenbahnverordnung vom 23. November 1983
		 SR 742.141.1
	;b. die elektrischen Anlagen von Seilbahnen nach der Seilbahnverordnung vom 21. Dezember 2006
		 SR 743.011
	;c. die Beleuchtung von Strassen und öffentlichen Plätzen.
		 Fassung gemäss Beilage 2 Ziff. II 3 der V vom 16. Nov. 2011, in Kraft seit 1. Juli 2012 (AS 2011 6233).

**art_2 ⬅ ZITIERT**
Art. 2Begriffe1 Elektrische Installationen sind:a. Hausinstallationen nach Artikel 14 des EleG;b. Installationen, die aus einer Hausinstallation gespeist werden, mit ihr örtlich zusammenhängen und sich auf einem Areal befinden, über das der Inhaber der speisenden Hausinstallation das Verfügungsrecht hat, sowie Verbindungsleitungen zwischen Hausinstallationen, die über privaten oder öffentlichen Grund führen;c. Energieerzeugungsanlagen
		 Ausdruck gemäss Ziff. I der V vom 23. Aug. 2017, in Kraft seit 1. Jan. 2018  (AS 2017 4981). Die Änd. wurde im ganzen Text berücksichtigt.
	 mit oder ohne Verbindung zu einem Niederspannungsverteilnetz;d. stromverteilende und stromverbrauchende elektrische Installationen, die unmittelbar aus dem öffentlichen Niederspannungsverteilnetz gespeist werden, insbesondere solche für:1. Tunnel und andere unterirdische Bauten,2. Rohrleitungen und Tankanlagen für Treib- und Brennstoffe,3. Campingplätze, Bootsanlegestellen usw.,4. Baustellen, Märkte, Zirkus- und Schaustellerbetriebe, Billettautomaten, Reklamebeleuchtung an öffentlichen Haltestellen, Beleuchtung von öffentlichen Gebäuden und Einrichtungen;5. Frisch- und Abwasserreinigungsanlagen;e. elektrische Installationen in klassifizierten Bauten und Anlagen des Militärs;f. Installationen in Zivilschutzbauten;g. ortsfeste Erzeugnisse oder provisorische Installationen, die an Installationen nach den Buchstaben a–f fest angeschlossen werden;h. elektrische Installationen auf Schiffen.2 Grenzstelle zwischen der Anschlussleitung des Niederspannungsverteilnetzes und der elektrischen Installation sind die Eingangsklemmen am Anschlussüberstromunterbrecher.3 Netzbetreiberinnen sind privat- und öffentlichrechtlich organisierte Unternehmen, welche ein Elektrizitätsverteilnetz für die Belieferung von Endverbraucherinnen und -verbrauchern betreiben.

**art_3**
Art. 3Grundlegende Anforderungen an die Sicherheit1 Elektrische Installationen müssen nach den anerkannten Regeln der Technik erstellt, geändert, in Stand gehalten und kontrolliert werden. Sie dürfen bei bestimmungsgemässem und möglichst auch bei voraussehbarem unsachgemässem Betrieb oder Gebrauch sowie in voraussehbaren Störungsfällen weder Personen noch Sachen oder Tiere gefährden.
		 Fassung gemäss Ziff. I der V vom 23. Aug. 2017, in Kraft seit 1. Jan. 2018  (AS 2017 4981).
	2 Als anerkannte Regeln der Technik gelten insbesondere die Normen von IEC
		 International Electrotechnical Commission
	 und CENELEC
		 Comité Européen de Normalisation ELECtrotechnique
	. Wo international harmonisierte Normen fehlen, gelten die schweizerischen Normen
		 Die Liste der Titel der Normen sowie deren Texte können kostenlos eingesehen und gegen Bezahlung bezogen werden bei der Schweizerischen Normen-Vereinigung (SNV), Sulzerallee 70, 8404 Winterthur; 
				www.snv.ch
			.
	.3 Bestehen keine spezifischen technischen Normen, so sind sinngemäss anwendbare Normen oder allfällige technische Weisungen zu berücksichtigen.

**art_4**
Art. 4Grundlegende Anforderungen zur Vermeidung von Störungen1 Elektrische Installationen müssen, soweit dies ohne aussergewöhnlichen Aufwand möglich ist, so erstellt, geändert und in Stand gehalten werden, dass sie den bestimmungsgemässen Gebrauch von anderen elektrischen Installationen, elektrischen Erzeugnissen und Schwachstrominstallationen nicht in unzumutbarer Weise stören.2 Störungsgefährdete elektrische Installationen müssen, soweit dies ohne aussergewöhnlichen Aufwand möglich ist, so erstellt, geändert und in Stand gehalten werden, dass ihr bestimmungsgemässer Gebrauch nicht durch andere elektrischen Installationen oder elektrische Erzeugnisse in unzumutbarer Weise gestört wird.3 Für die elektromagnetische Verträglichkeit von Erzeugnissen, die in die elektrischen Installationen eingebaut oder daran angeschlossen werden, gelten die Bestimmungen der Verordnung vom 25. November 2015
		 SR 734.5
	 über die elektromagnetische Verträglichkeit
		 Fassung gemäss Art. 30 Abs. 2 Bst. d der V vom 25. Nov. 2015 über die elektromagnetische Verträglichkeit, in Kraft seit 20. April 2016 (AS 2016 119).
	.
		 Bezeichnung gemäss Anhang 3 Ziff. II 5 der V vom 18. Nov. 2009 über die elektromagnetische Verträglichkeit, in Kraft seit 1. Jan. 2010 (AS 2009 6243).
	4 Für den Schutz vor nichtionisierender Strahlung gelten die Bestimmungen der Verordnung vom 23. Dezember 1999
		 SR 814.710
	 über den Schutz vor nichtionisierender Strahlung.5 Treten trotz Beachtung der anerkannten Regeln der Technik unzumutbare Beeinflussungen auf, die nur mit grossem Aufwand beseitigt werden können, so suchen sich die Beteiligten zu verständigen. Können sie sich nicht einigen, so entscheidet das UVEK; es hört zuvor die beteiligten Kontrollstellen (Art. 21 EleG) an.

**art_5 ⬅ ZITIERT**
Art. 5Pflichten des Eigentümers einer elektrischen Installation1 Der Eigentümer oder der von ihm bezeichnete Vertreter sorgt dafür, dass die elektrischen Installationen ständig den Anforderungen der Artikel 3 und 4 entsprechen. Er muss auf Verlangen den entsprechenden Sicherheitsnachweis erbringen.2 Er hat zu diesem Zweck die technischen Unterlagen der Installation (z. B. Installationsschema, Installationspläne, Betriebsanleitungen usw.), die ihm vom Anlagenersteller oder Elektroplaner
		 In dieser V sind mit der maskulinen Form der Berufsbezeichnungen und Funktionen stets Personen beiderlei Geschlechts gemeint.
	 ausgehändigt werden müssen, während ihrer ganzen Lebensdauer und die Grundlagen für den Sicherheitsnachweis nach Artikel 37 während mindestens einer Kontrollperiode gemäss Anhang aufzubewahren.3 Er muss Mängel unverzüglich beheben lassen.4 Wer eine elektrische Installation, die im Eigentum eines Dritten steht, unmittelbar betreibt und nutzt, muss festgestellte Mängel dem Eigentümer bzw. dessen Vertreter nach Massgabe der Regelung seines Nutzungsrechtes unverzüglich melden und deren Behebung veranlassen.


### StromVG (SR 734.7)

#### 4. Kapitel: Elektrizitätskommission

**art_21**
Art. 21Organisation1 Der Bundesrat bestellt die aus fünf bis sieben Mitgliedern bestehende Elektrizitätskommission (ElCom); er bezeichnet das Präsidium und das Vizepräsidium. Die Mitglieder müssen unabhängige Sachverständige sein. Sie dürfen nicht Organen von juristischen Personen angehören, die Tätigkeiten im Bereich der Elektrizitätswirtschaft ausüben, oder in einem Dienstleistungsverhältnis zu solchen juristischen Personen stehen.2 Die ElCom untersteht in ihren Entscheiden keinen Weisungen vom Bundesrat und vom Eidgenössischen Departement für Umwelt, Verkehr, Energie und Kommunikation. Sie ist von den Verwaltungsbehörden unabhängig. Sie verfügt über ein eigenes Sekretariat.3 …
		 Aufgehoben durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, mit Wirkung seit 1. Jan. 2025 (AS 2024 679;  BBl 2021 1666).
	4 Die ElCom erlässt ein Reglement über ihre Organisation und Geschäftsführung, das der Genehmigung des Bundesrates bedarf.5 Die Kosten der ElCom werden durch Verwaltungsgebühren gedeckt. Der Bundesrat regelt die Einzelheiten.

**art_22 ⬅ ZITIERT**
Art. 22Aufgaben1 Die ElCom überwacht die Einhaltung dieses Gesetzes, trifft die Entscheide und erlässt die Verfügungen, die für den Vollzug dieses Gesetzes und der Ausführungsbestimmungen notwendig sind.2 Sie hat sowohl im Streitfall als auch von Amtes wegen insbesondere folgende Aufgaben:a. Sie entscheidet über den Netzzugang und die Netznutzungsbedingungen; sie kann den Netzzugang vorsorglich verfügen.b. Sie überprüft die Tarife und die Entgelte für die Netznutzung und für die Elektrizitätslieferungen in der Grundversorgung sowie die Messtarife und das Messentgelt nach Artikel 17a Absätze 2 und 3; vorbehalten bleiben Abgaben und Leistungen an Gemeinwesen; sie kann die Absenkung von Tarifen verfügen oder deren Erhöhung untersagen.c. Sie erteilt die Bewilligungen für die Vergütungen nach Artikel 15b Absatz 3 und für Zählerergänzungen nach Artikel 17abis Absatz 8 und entscheidet über die Verwendung der Einnahmen nach Artikel 17 Absatz 5.d. Bei der netzdienlichen Nutzung von Flexibilität trifft sie Entscheide über:1. die garantierten Nutzungen;2. die Anpassung missbräuchlicher Vergütungen.e. Im Zusammenhang mit Massnahmen bei Gefährdung des sicheren Übertragungsnetzbetriebs (Art. 20a) verfügt sie nötigenfalls den Abschluss einer Vereinbarung zwischen den jeweiligen Parteien, einschliesslich der Vorgaben zum notwendigen Mindestinhalt; ausserdem entscheidet sie über die Zulässigkeit und die Kostenfolgen von angeordneten Massnahmen und von bei Nichtbefolgung solcher Anordnungen getroffenen Ersatzmassnahmen.f. Sie trifft die Entscheide zur Energiereserve (Art. 8b), insbesondere auferlegt sie Sanktionen oder ordnet andere Massnahmen an.g. Sie prüft die Kosten und Entgelte des Datenplattformbetreibers nach Artikel 17h Absatz 1 für die Errichtung und den Betrieb der Datenplattform, seine Unabhängigkeit und die Beschränkung seiner Tätigkeit auf die vorgesehenen Aufgaben.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025, Bst. b.–d. seit 1. Jan. 2026 (AS 2024 679; BBl 2021 1666).
	2bis Die ElCom prüft den von der nationalen Netzgesellschaft vorgelegten Mehrjahresplan, insbesondere den Bedarf an den darin vorgesehenen Projekten. Sie teilt der nationalen Netzgesellschaft das Ergebnis der Prüfung innerhalb von neun Monaten nach Einreichung schriftlich mit.
		 Eingefügt durch Ziff. I 2 des BG vom 15. Dez. 2017 über den Um- und Ausbau der Stromnetze, in Kraft seit 1. Juni 2021 (AS 2019 1349; BBl 2016 3865).
	3 Die ElCom beobachtet und überwacht die Entwicklung der Elektrizitätsmärkte im Hinblick auf eine sichere und erschwingliche Versorgung in allen Landesteilen. Sie überprüft zu diesem Zweck insbesondere den Zustand und Unterhalt des Übertragungsnetzes sowie die regionale Ausgewogenheit der Investitionen der nationalen Netzgesellschaft.4 Zeichnet sich mittel- oder langfristig eine erhebliche Gefährdung der inländischen Versorgungssicherheit ab, unterbreitet die ElCom dem Bundesrat Vorschläge für Massnahmen nach Artikel 9.5 Die ElCom koordiniert ihre Tätigkeit mit ausländischen Regulierungsbehörden und vertritt die Schweiz in den entsprechenden Gremien.6 Die ElCom orientiert die Öffentlichkeit über ihre Tätigkeit und erstattet dem Bundesrat jährlich einen Tätigkeitsbericht.

**art_22_a**
Art. 22a
		 Eingefügt durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	Veröffentlichung von Qualitäts- und Effizienzvergleichen1 Die ElCom vergleicht in ihrem Regulierungsbereich (Art. 22 Abs. 1 und 2) die Verteilnetzbetreiber mit dem Ziel, die Transparenz für die Endverbraucher zu verbessern und zu einer angemessenen Qualität und einer erhöhten Effizienz der Leistungen beizutragen. Sie veröffentlicht die Ergebnisse, bezogen auf einzelne Verteilnetzbetreiber oder Gruppen von Verteilnetzbetreibern, mittels einer vergleichenden Darstellung.2 Die ElCom stellt insbesondere in den folgenden Bereichen Vergleiche an:a. Versorgungsqualität;b. Netznutzungstarife und anrechenbare Netzkosten;c. Elektrizitätstarife;d. Qualität der Dienstleistungen im Netzbereich;e. Investitionen in intelligente Netze;f. Messwesen;g. Wahrnehmung von Veröffentlichungs- und Bekanntgabepflichten.3 Das BFE evaluiert die Vergleiche alle vier Jahre in einem Bericht. Sind keine genügenden Effizienzsteigerungen im Netzbereich mit entsprechenden Auswirkungen auf die Netzkosten feststellbar, so unterbreitet der Bundesrat der Bundesversammlung einen Erlassentwurf für die Einführung einer Anreizregulierung.

**art_23 ⬅ ZITIERT**
Art. 23
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	Rechtspflege1 Gegen die Verfügungen der ElCom kann nach den allgemeinen Bestimmungen über die Bundesrechtspflege Beschwerde geführt werden.2 Die ElCom ist zur Beschwerde an das Bundesgericht berechtigt.

#### 2. Abschnitt: Netzzugang und Netznutzungsentgelt

**art_13**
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

**art_15 ⬅ ZITIERT**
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

#### 1. Abschnitt: Gewährleistung der Grundversorgung

**art_5**
Art. 5Netzgebiete und Anschlussgarantie1 Die Kantone bezeichnen die Netzgebiete der auf ihrem Gebiet tätigen Netzbetreiber. Die Zuteilung eines Netzgebietes muss diskriminierungsfrei und transparent erfolgen; sie kann mit einem Leistungsauftrag an den Netzbetreiber verbunden werden.
		 Fassung gemäss Ziff. I 2 des BG vom 23. Dez. 2011, in Kraft seit 1. Juli 2012  (AS 2012 3229; BBl 2011 2901 3907).
	2 Netzbetreiber sind verpflichtet, in ihrem Netzgebiet alle Endverbraucher innerhalb der Bauzone und ganzjährig bewohnte Liegenschaften und Siedlungen ausserhalb der Bauzone sowie alle Elektrizitätserzeuger an das Elektrizitätsnetz anzuschliessen.3 Die Kantone können auf ihrem Gebiet tätige Netzbetreiber dazu verpflichten, Endverbraucher auch ausserhalb ihres Netzgebietes an das Netz anzuschliessen.4 Die Kantone können Bestimmungen über Anschlüsse ausserhalb der Bauzone sowie über deren Bedingungen und Kosten erlassen.5 Der Bundesrat legt transparente und diskriminierungsfreie Regeln für die Zuordnung von Endverbrauchern zu einer bestimmten Spannungsebene fest. Er kann entsprechende Regeln für Elektrizitätserzeuger und Netzbetreiber festlegen. Er kann die Endverbraucher und Netzbetreiber beim Wechsel von Anschlüssen zur anteilsmässigen Abgeltung von Kapitalkosten nicht mehr oder nur noch teilweise genutzter Anlagen und zeitlich befristet zum Ausgleich der Beeinträchtigung der Netznutzungsentgelte verpflichten.

**art_6 ⬅ ZITIERT**
Art. 6Lieferpflicht und Tarifgestaltung in der Grundversorgung
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	1 Die Verteilnetzbetreiber treffen die erforderlichen Massnahmen, damit sie in ihrem Netzgebiet den festen Endverbrauchern und den Endverbrauchern, die auf den Netzzugang verzichten, jederzeit die gewünschte Menge an Elektrizität mit der erforderlichen Qualität und zu angemessenen Tarifen liefern können.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	2 Als feste Endverbraucher im Sinne dieses Artikels gelten die Haushalte und die anderen Endverbraucher mit einem Jahresverbrauch von weniger als 100 MWh pro Verbrauchsstätte.2bis Die Verteilnetzbetreiber bieten in der Grundversorgung als Standard ein Elektrizitätsprodukt an, das insbesondere auf der Nutzung von inländischer erneuerbarer Energie beruht (Standardstromprodukt).
		 Eingefügt durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	3 Die Verteilnetzbetreiber legen in ihren Netzgebieten für feste Endverbraucher mit gleichartiger Verbrauchscharakteristik, die von der gleichen Spannungsebene Elektrizität beziehen, einen einheitlichen Elektrizitätstarif fest.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	 Die Elektrizitätstarife sind für mindestens ein Jahr fest und sind aufgeschlüsselt nach Netznutzung, Energielieferung, Abgaben und Leistungen an Gemeinwesen zu veröffentlichen.4 Für die Festlegung des Tarifbestandteils der Netznutzung gelten die Artikel 14−15a. Für den Tarifbestandteil der Energielieferung haben die Verteilnetzbetreiber eine Kostenträgerrechnung zu führen.
		 Fassung des ersten und zweiten Satzes gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025  (AS 2024 679; BBl 2021 1666).
	 Der Umstand, dass feste Endverbraucher gegebenenfalls auch Energie einspeisen, darf bei der Festlegung des Tarifbestandteils der Energielieferung nicht berücksichtigt werden.
		 Fassung gemäss Anhang Ziff. II 9 des Energiegesetzes vom 30. Sept. 2016, in Kraft seit 1. Jan. 2018 (AS 2017 6839; BBl 2013 7561).
	5 Die Verteilnetzbetreiber setzen in der Grundversorgung die folgenden, durch den Bundesrat festzulegenden Mindestanteile an Elektrizität ab:a. einen Mindestanteil von ihrer erweiterten Eigenproduktion aus erneuerbaren Energien aus dem Inland;b. einen Mindestanteil Elektrizität aus erneuerbaren Energien aus Anlagen im Inland; reicht ihre erweiterte Eigenproduktion dafür nicht, so beschaffen sie die nötigen inländischen Mengen über mittel- und langfristige Bezugsverträge.
		 Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	5bis Die Verteilnetzbetreiber beachten ausserdem die folgenden Grundsätze:a. Sie beschaffen die erforderliche Elektrizität mit Beschaffungsstrategien, die sie möglichst gegen Marktpreisschwankungen absichern.b. Sie trennen die Beschaffungen für die Grundversorgung einerseits und für die Endverbraucher, die von ihrem Netzzugang Gebrauch machen, andererseits; sie weisen die Bezugsverträge, mit der ganzen oder einem Teil der Elektrizitätsmenge, mit Wirkung für die gesamte Laufzeit dem jeweiligen Segment zu und dokumentieren dies.c. Sie können die Beschaffungen ohne Ausschreibung vornehmen, gewährleisten aber ein transparentes und diskriminierungsfreies Verfahren.d. In die Grundversorgungstarife dürfen nebst einem angemessenen Gewinn eingerechnet werden:1. bei eigenen Anlagen oder beteiligungsbedingten Bezügen: die durchschnittlichen Gestehungskosten dieser ganzen Produktion;2. bei Bezugsverträgen: die Beschaffungskosten;3. bei Abnahmen nach Artikel 15 EnG
		  SR 730.0
	: die entsprechende Vergütung.
		 Eingefügt durch Ziff. I 2 des BG vom 15. Dez. 2017 über den Um- und Ausbau der Stromnetze (AS 2019 1349; BBl 2016 3865). Fassung gemäss Ziff. I 2 des BG vom  29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	5ter Die Verteilnetzbetreiber dürfen Kosten aufgrund von Zielvorgaben zur Steigerung der Effizienz nach Artikel 46b EnG nur anteilsmässig den festen Endverbrauchern und den Endverbrauchern, die auf den Netzzugang verzichten, belasten. Der Bundesrat kann diese Kosten begrenzen.
		 Eingefügt durch Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).
	6 Feste Endverbraucher haben keinen Anspruch auf Netzzugang nach Artikel 13 Absatz 1.7 Für den Zusammenschluss zum Eigenverbrauch gelten die Artikel 17 und 18 EnG.
		 Eingefügt durch Anhang Ziff. II 9 des Energiegesetzes vom 30. Sept. 2016  (AS 2017 6839; BBl 2013 7561). Fassung gemäss Ziff. I 2 des BG vom 29. Sept. 2023 über eine sichere Stromversorgung mit erneuerbaren Energien, in Kraft seit 1. Jan. 2025 (AS 2024 679; BBl 2021 1666).

**art_7**
Art. 7
		 Nicht in Kraft gesetzt.


### StromVV (SR 734.71)

#### 2. Abschnitt: Netzzugang und Netznutzungsentgelt (Auszug, 25 Art. total)

*[... 1 weitere Artikel ausgelassen ...]*

**art_11**
Art. 11Netzzugang der Endverbraucher1 Massgebend für den Anspruch auf Netzzugang von Endverbrauchern ist der innerhalb der letzten 12 Monate vor der letzten Ablesung ausgewiesene Jahresverbrauch. Als Jahresverbrauch gilt die Summe der vom Endverbraucher pro Verbrauchsstätte und Jahr bezogenen elektrischen Energie und der selbst erzeugten elektrischen Energie. Eine Verbrauchsstätte ist eine Betriebsstätte eines Endverbrauchers, die eine wirtschaftliche und örtliche Einheit bildet und einen tatsächlichen eigenen Jahresverbrauch aufweist, unabhängig davon, ob sie über einen oder mehrere Ein- bzw. Ausspeisepunkte verfügt.2 Endverbraucher mit einem Jahresverbrauch von mindestens 100 MWh, die nicht bereits Elektrizität gestützt auf einen schriftlichen, individuell ausgehandelten Liefervertrag beziehen, können dem Betreiber des Verteilnetzes in ihrem Netzgebiet jeweils bis zum 31. Oktober mitteilen, dass sie von ihrem Anspruch auf Netzzugang ab 1. Januar des folgenden Jahres Gebrauch machen. Damit entfällt die Lieferpflicht des Betreibers des Verteilnetzes nach Artikel 6 StromVG endgültig.2bis Nimmt eine Verbrauchsstätte, für die zuvor bereits einmal vom Anspruch auf Netzzugang Gebrauch gemacht wurde, an einem bereits bestehenden oder neu zu gründenden Zusammenschluss zum Eigenverbrauch teil, so schliesst dies die Lieferpflicht des Betreibers des Verteilnetzes gegenüber dem Zusammenschluss nicht aus. Beansprucht der Zusammenschluss diese Lieferpflicht, so kann der Anspruch auf Netzzugang für die betreffende Verbrauchsstätte frühestens nach Ablauf von sieben Jahren seit ihrer Teilnahme am Zusammenschluss wieder ausgeübt werden.
		 Eingefügt durch Ziff. I der V vom 23. Nov. 2022, in Kraft seit 1. Jan. 2023  (AS 2022 772).
	3 Ein Endverbraucher mit einem geschätzten Jahresverbrauch von mindestens 100 MWh, der neu an das Verteilnetz angeschlossen wird, teilt dem Netzbetreiber 2 Monate vor Inbetriebnahme seines Anschlusses mit, ob er von seinem Anspruch auf Netzzugang Gebrauch macht.4 Anspruch auf Netzzugang haben auch Endverbraucher, die an Elektrizitätsleitungen mit kleiner räumlicher Ausdehnung zur Feinverteilung nach Artikel 4 Absatz 1 Buchstabe a StromVG angeschlossen sind, sofern sie einen Jahresverbrauch von mindestens 100 MWh aufweisen. Die betroffenen Parteien vereinbaren die Modalitäten zur Nutzung dieser Elektrizitätsleitungen.

**art_12**
Art. 12Anrechenbare Betriebskosten1 …
		 Aufgehoben durch Ziff. I der V vom 3. April 2019, mit Wirkung seit 1. Juni 2019  (AS 2019 1381).
	2 Die Netzbetreiber legen transparente, einheitliche und diskriminierungsfreie Richtlinien für die Ermittlung der Betriebskosten fest.

**art_13 ⬅ ZITIERT**
Art. 13Anrechenbare Kapitalkosten1 Die Netzbetreiber legen in transparenten und diskriminierungsfreien Richtlinien für die verschiedenen Anlagen und Anlageteile einheitliche und sachgerechte Nutzungsdauern fest.2 Die jährlichen kalkulatorischen Abschreibungen berechnen sich aufgrund der Anschaffungs- bzw. Herstellkosten der bestehenden Anlagen bei linearer Abschreibung über eine festgelegte Nutzungsdauer auf den Restwert Null. Als Anschaffungs- bzw. Herstellkosten gelten nur die Baukosten der betreffenden Anlagen.3 Für die jährliche Verzinsung der für den Betrieb der Netze notwendigen Vermögenswerte gilt Folgendes:
		 Fassung gemäss Ziff. I der V vom 30. Jan. 2013, in Kraft seit 1. März 2013  (AS 2013 559).
	a. Als betriebsnotwendige Vermögenswerte dürfen höchstens berechnet werden:1. die Anschaffungs- bzw. Herstellrestwerte der bestehenden Anlagen, die sich aufgrund der Abschreibungen nach Absatz 2 per Ende des Geschäftsjahres ergeben; und2. das betriebsnotwendige Nettoumlaufvermögen.b.
		 Fassung gemäss Ziff. I der V vom 30. Jan. 2013, in Kraft seit 1. März 2013  (AS 2013 559).
	 Der kalkulatorische Zinssatz entspricht dem Satz der durchschnittlichen Kosten des eingesetzten Kapitals (durchschnittlicher Kapitalkostensatz, Weighted Average Cost of Capital, WACC).3bis Das UVEK legt den WACC, basierend auf der Berechnung des BFE gemäss den Vorgaben von Anhang 1, jährlich fest. Es konsultiert dazu vorgängig die ElCom.
		 Eingefügt durch Ziff. I der V vom 30. Jan. 2013 (AS 2013 559). Fassung gemäss Ziff. I der V vom 12. Febr. 2025, in Kraft seit 1. März 2025 (AS 2025 121).
	3ter Es veröffentlicht den WACC für das Folgejahr jeweils bis Ende März im Internet und im Bundesblatt.
		 Eingefügt durch Ziff. I der V vom 12. Febr. 2025, in Kraft seit 1. März 2025  (AS 2025 121).
	4 Können die ursprünglichen Anschaffungs- bzw. Herstellkosten für bestehende Anlagen ausnahmsweise nicht mehr festgestellt werden, so sind sie wie folgt zu berechnen: Die Wiederbeschaffungspreise werden transparent mit sachgerechten, offiziell ausgewiesenen Preisindizes auf den Anschaffungs- bzw. Herstellzeitpunkt zurückgerechnet. Bereits in Rechnung gestellte Betriebs- und Kapitalkosten für betriebsnotwendige Vermögenswerte sind dabei in Abzug zu bringen. In jedem Fall ist höchstens der Wert einer vergleichbaren Anlage anrechenbar. Vom so ermittelten Wert sind 20 Prozent in Abzug zu bringen.
		 Fassung gemäss Ziff. I der V vom 12. Dez. 2008, in Kraft seit 1. Jan. 2009  (AS 2008 6467).

**art_13_a**
Art. 13a
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 706).
	Kostenzuordnung für Massnahmen bei Gefährdung des sicheren ÜbertragungsnetzbetriebsDie folgenden Kosten sind nicht als Kosten für Massnahmen bei Gefährdung des sicheren Übertragungsnetzbetriebs nach Artikel 20a Absatz 5 StromVG anrechenbar:a. von Verteilnetzbetreibern für Massnahmen, die zu ihren regulären Aufgaben nach Artikel 8 Absatz 1 Buchstabe a StromVG gehören;b. von Erzeugern, Endverbrauchern und Speicherbetreibern für Massnahmen zur Unterstützung von Verteilnetzbetreibern nach Artikel 8 Absatz 1bis erster Satz StromVG.

**art_13_a_bis**
Art. 13abis 
		 Ursprünglich: Art. 13a. Eingefügt durch Ziff. I der V vom 1. Nov. 2017 (AS 2017 7109). Fassung gemäss Ziff. I der V vom 19. Febr. 2025, in Kraft seit 1. Jan. 2026  (AS 2025 139).
	Anrechenbare Kosten von Steuer- und Regelsystemen1 Als anrechenbare Kosten gelten die Kapital- und Betriebskosten von Steuer- und Regelsystemen, die für die netzdienliche Nutzung der Flexibilität nach Artikel 19a eingesetzt werden, einschliesslich der ausgerichteten Vergütung.2 Die Netzbetreiber legen transparente und diskriminierungsfreie Richtlinien zu den Bestandteilen intelligenter Steuer- und Regelsysteme fest, insbesondere zu den installationstechnischen Vorbereitungen.

**art_13_b**
Art. 13b
		 Eingefügt durch Ziff. I der V vom 3. April 2019, in Kraft seit 1. Juni 2019  (AS 2019 1381).
	Anrechenbare Kosten von innovativen Massnahmen für intelligente Netze1 Als innovative Massnahme für intelligente Netze gilt das Erproben und Nutzen neuartiger Methoden und Produkte aus Forschung und Entwicklung zum Zwecke einer zukünftigen Erhöhung der Sicherheit, Leistungsfähigkeit oder Effizienz des Netzes.2 Die Kosten solcher Massnahmen gelten bis zu einem Betrag von höchstens 1 Prozent der anrechenbaren Betriebs- und Kapitalkosten des Netzbetreibers im betreffenden Jahr als anrechenbare Kosten, wobei jährlich höchstens die folgenden Beträge angerechnet werden dürfen:a. eine Million Franken für innovative Massnahmen der nationalen Netzgesellschaft; undb. 500 000 Franken für innovative Massnahmen der übrigen Netzbetreiber.3 Die Netzbetreiber dokumentieren ihre innovativen Massnahmen und veröffentlichen die Dokumentation. Sie beschreiben namentlich das Projekt, die angewendete Methode, den erwarteten und den erzielten Nutzen sowie die Auslagen. Die ElCom kann Mindestanforderungen festlegen.

*[... 19 weitere Artikel bis Ende des Abschnitts ...]*

#### 2. Abschnitt: Grundversorgung

**art_4 ⬅ ZITIERT**
Art. 4
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 706).
	Grundversorgungstarife1 Die Verteilnetzbetreiber müssen die Grundversorgungstarife pro Kalenderjahr (Tarifjahr) festlegen.2 Das Entgelt für die in der Grundversorgung gelieferte Elektrizität (Art. 6 Abs. 5bis Bst. d StromVG) darf die anrechenbaren Energiekosten nicht übersteigen.3 Für die Berechnung der anrechenbaren Energiekosten gelten die folgenden Grundsätze:a. Als anrechenbare Energiekosten gelten:1. die Gestehungskosten einer effizienten Produktion abzüglich allfälliger Fördermittel;2. die durchschnittlichen Beschaffungskosten der zu angemessenen Bedingungen abgeschlossenen Bezugsverträge, die der Grundversorgung zugeordnet sind;3. die Vergütung nach Artikel 15 Absatz 1 des Energiegesetzes vom 30. September 2016
		  SR 730.0
	 (EnG), einschliesslich der allfälligen Vergütung des Herkunftsnachweises;4. die der Grundversorgung zuzuordnenden Vertriebs- und Verwaltungskosten;5. ein angemessener Gewinn, der maximal den jährlichen kalkulatorischen Zinsen auf dem betriebsnotwendigen Nettoumlaufvermögen entspricht; das Nettoumlaufvermögen ist auf Basis der anrechenbaren Kosten nach den Ziffern 1–4 und unter Berücksichtigung der Rechnungsperiodizität zu berechnen; es gilt der kalkulatorische Zinssatz nach Anhang 1.b. Als anrechenbare Gestehungskosten einer effizienten Produktion, einschliesslich des Wertes der Herkunftsnachweise, gelten:1. die Betriebskosten für die mit dem Betrieb der Erzeugungsanlagen direkt zusammenhängenden Leistungen; und2. die Kapitalkosten, höchstens bestehend aus den kalkulatorischen Abschreibungen und den kalkulatorischen Zinsen auf Basis der Restwerte der ursprünglichen Anschaffungs- oder Herstellkosten der bestehenden Erzeugungsanlagen per Ende des Geschäftsjahres; vor der Verzinsung sind die jährlichen Abschreibungen vorzunehmen; die Verzinsung erfolgt unter Anwendung des kalkulatorischen Zinssatzes nach Anhang 3 der Energieförderungsverordnung vom 1. November 2017
		 SR 730.03
	 (EnFV).c. Bei der Ermittlung der durchschnittlichen Gestehungskosten der Elektrizitätserzeugung aus eigenen Anlagen und aus beteiligungsbedingten Bezügen ist unerheblich, ob die erzeugten Elektrizitätsmengen in der Grundversorgung oder anderweitig abgesetzt werden.d. Die Verteilnetzbetreiber verwenden vorrangig Herkunftsnachweise, die aus ihrer erweiterten Eigenproduktion (Art. 4 Abs. 1 Bst. cbis StromVG) stammen.e. Im Rahmen der Vergütung nach Artikel 15 Absatz 1 EnG sind die folgenden Kosten anrechenbar:1. mit Abnahme des Herkunftsnachweises: maximal die Gestehungskosten nach Artikel 4 Absatz 3 in der am 1. Juli 2024
		  AS 2019 1381, 3479; 2022 772
	 geltenden Fassung abzüglich allfälliger Fördermittel nach Artikel 4a in der am 1. Juli 2024
		  AS 2019 1381; 2022 772
	 geltenden Fassung;2. ohne Abnahme des Herkunftsnachweises: maximal der schweizweit harmonisierte Preis nach Artikel 15 Absatz 1 EnG zum Zeitpunkt der Einspeisung oder die Minimalvergütung.4 Die Zuweisung nach Artikel 6 Absatz 5bis Buchstabe b StromVG der Bezugsverträge muss jeweils per 31. August für das nächste Tarifjahr in der Kostenträgerrechnung ausgewiesen werden. Neu abgeschlossene Bezugsverträge dürfen nur soweit der Grundversorgung zugeordnet werden, wie sie für die Deckung des voraussichtlichen Verbrauchs in der Grundversorgung notwendig sind.

**art_4_a**
Art. 4a
		 Eingefügt durch Ziff. I der V vom 3. April 2019 (AS 2019 1381; 2022 772). Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025 (AS 2024 706).
	Mindestanteile aus erneuerbaren Energien1 Der Mindestanteil der erweiterten Eigenproduktion aus erneuerbaren Energien aus dem Inland (Art. 6 Abs. 5 Bst. a StromVG), der in der Grundversorgung abgesetzt werden muss, beträgt ab dem Tarifjahr 2026 50 Prozent. Solange mindestens 80 Prozent der in der Grundversorgung abgesetzten Elektrizität aus dieser erweiterten Eigenproduktion stammt, müssen die Verteilnetzbetreiber diesen Mindestanteil nicht einhalten.2 Der Mindestanteil aus erneuerbaren Energien aus Anlagen im Inland (Art. 6 Abs. 5 Bst. b StromVG) beträgt ab dem Tarifjahr 2026 20 Prozent der in der Grundversorgung abgesetzten Elektrizität. Ist zur Erreichung dieses Mindestanteils der Abschluss von Bezugsverträgen erforderlich, so müssen diese eine Laufzeit von mindestens drei Jahren haben.3 Die Verteilnetzbetreiber legen die Prozentsätze gemäss den Absätzen 1 und 2 jeweils per 31. August für das nächste Tarifjahr in der Kostenträgerrechnung (Art. 6 Abs. 4 Satz 2 StromVG) fest.4 Sie müssen der ElCom zum Nachweis der Einhaltung der Mindestanteile auf Verlangen die entsprechenden Beteiligungen und die mittel- und langfristigen Bezugsverträge vorlegen.

**art_4_b**
Art. 4b
		 Eingefügt durch Ziff. I der V vom 3. April 2019 (AS 2019 1381; 2022 772). Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025 (AS 2024 706).
	StandardstromproduktDie Verteilnetzbetreiber müssen bei der Stromkennzeichnung ab dem Tarifjahr 2028 gegenüber den Endverbrauchern, die mit dem Standardstromprodukt (Art. 6 Abs. 2bis StromVG) versorgt werden, für mindestens zwei Drittel der in jedem Quartal gelieferten Elektrizität Herkunftsnachweise verwenden, die eine inländische und erneuerbare Herkunft des Stroms belegen.

**art_4_c**
Art. 4c
		 Eingefügt durch Ziff. I der V vom 3. April 2019 (AS 2019 1381; 2022 772). Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025 (AS 2024 706).
	Absicherung gegen MarktpreisschwankungenDie Verteilnetzbetreiber müssen Strategien für eine strukturierte Beschaffung festlegen, umsetzen und dokumentieren, um sich gegen Marktpreisschwankungen abzusichern. Werden zur Sicherstellung der benötigten Elektrizität Bezugsverträge abgeschlossen, so sind diese zeitlich gestaffelt abzuschliessen.

**art_4_d**
Art. 4d
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 706).
	Kosten für Massnahmen zur Effizienzsteigerung			1 Von den Kosten, die für Massnahmen zur Erreichung der Zielvorgaben zur Effizienzsteigerung anfallen, kann den Endverbrauchern mit Grundversorgung derjenige Anteil belastet werden, der ihrem Anteil am Referenzstromabsatz entspricht.2 Feste Endverbraucher und Endverbraucher, die auf den Netzzugang verzichtet haben und die für die Bestimmung des Referenzstromabsatzes nicht berücksichtigt werden (Art. 51a Abs. 2 der Energieverordnung vom 1. November 2017
		 SR 730.01
	 [EnV]), dürfen nicht mit Kosten belastet werden.3 Die Kosten sind nur anrechenbar, wenn die Verteilnetzbetreiber:a. die Massnahmen in einem transparenten, diskriminierungsfreien und marktorientierten Verfahren in Auftrag gegeben haben;b. die Nachweise von Massnahmen höchstens zu marktüblichen Ansätzen erworben haben;c. die Massnahmen kostenbasiert, jedoch höchstens zu marktüblichen Ansätzen selber umgesetzt haben.

**art_4_e**
Art. 4e
		 Eingefügt durch Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 706).
	Mitteilung von Änderungen der Grundversorgungstarife				 			1 Die Verteilnetzbetreiber müssen Erhöhungen oder Senkungen der Grundversorgungstarife gegenüber Endverbrauchern mit Grundversorgung begründen. Aus der Begründung muss hervorgehen, welche Kostenveränderungen zur Erhöhung oder zur Senkung der Tarife führen.2 Die Verteilnetzbetreiber müssen der ElCom Erhöhungen der Grundversorgungstarife mit der den Endverbrauchern mitgeteilten Begründung jeweils per 31. August melden.

**art_4_f**
Art. 4f
		 Ursprünglich: Art. 4d. Eingefügt durch Ziff. I der V vom 23. Nov. 2022, in Kraft vom  1. Jan. 2023 bis zum 31. Dez. 2030 (AS 2022 772).
	Deckungsdifferenzen in der Grundversorgung1 Stimmt die Summe des Entgelts, das der Verteilnetzbetreiber für die Grundversorgung während eines Tarifjahres erhoben hat, nicht mit den anrechenbaren Energiekosten überein (Deckungsdifferenz), so muss er diese Abweichung innert der nächsten drei Tarifjahre ausgleichen. Bei einer Unterdeckung kann er auf den Ausgleich verzichten.2 In begründeten Fällen kann die ElCom den Zeitraum zum Ausgleich einer Deckungsdifferenz verlängern.3 Der Zinssatz, den der Verteilnetzbetreiber gegenüber dem Endverbraucher anwenden muss, entspricht:a. bei einer Unterdeckung: höchstens dem Fremdkapitalkostensatz gemäss Anhang 1;b. bei einer Überdeckung: mindestens dem Fremdkapitalkostensatz gemäss Anhang 1.

**art_5**
Art. 5
		 Aufgehoben durch Ziff. I der V vom 20. Nov. 2024, mit Wirkung seit 1. Jan. 2025  (AS 2024 706).

#### 1. Kapitel: Allgemeine Bestimmungen

**art_1**
Art. 1Gegenstand und Geltungsbereich1 Diese Verordnung regelt die erste Phase der Strommarktöffnung, in welcher die festen Endverbraucher keinen Anspruch auf Netzzugang nach Artikel 13 Absatz 1 StromVG haben.2 Die Bestimmungen des StromVG, mit denen die Voraussetzungen für eine sichere Elektrizitätsversorgung geschaffen werden, gelten auch für das Bahnstromnetz nach Artikel 14a Absatz 2 StromVG. Es gelten insbesondere die Artikel 4 Absatz 1 Buchstaben a und b, 8, 9 und 11 StromVG, nicht jedoch Artikel 8a StromVG.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 706).
	3 Ein Frequenzumrichter innerhalb eines 50-Hz-Kraftwerks gilt nicht als Endverbraucher für den Teil der Elektrizität, den das 50-Hz-Kraftwerk erzeugt und zeitgleich in einer örtlich-wirtschaftlichen Einheit in das 16,7-Hz-Netz einspeist.
		 Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025  (AS 2024 706).
	3bis Die mit dem 50-Hz-Übertragungsnetz verbundenen Ein- beziehungsweise Ausspeisepunkte des Bahnstromnetzes gelten als ein einziger Ein- beziehungsweise Ausspeisepunkt.
		 Eingefügt durch Ziff. I der V vom 30. Jan. 2013 (AS 2013 559). Fassung gemäss Ziff. I der V vom 20. Nov. 2024, in Kraft seit 1. Jan. 2025 (AS 2024 706).
	4 Das StromVG und diese Verordnung gelten auch für grenzüberschreitende Elektrizitätsleitungen des Übertragungsnetzes, die mit Gleichstrom betrieben werden, und die erforderlichen Nebenanlagen.

**art_2 ⬅ ZITIERT**
Art. 2Begriffe1 In dieser Verordnung bedeuten:a. Fahrplan: in Leistungsmittelwerten vereinbarte Zeitreihe über die Lieferung bzw. den Bezug von elektrischer Energie in einem bestimmten Zeitraum;b.
		 Aufgehoben durch Ziff. I der V vom 11. Nov. 2015, mit Wirkung seit 1. Jan. 2016  (AS 2015 4789).
	 …c. Ein- bzw. Ausspeisepunkt: Netzpunkt, an welchem ein eingehender bzw. ausgehender Energiefluss erfasst und gezählt oder registriert wird (Messpunkt);d. Bilanzmanagement: Gesamtheit der technischen, organisatorischen und abrechnungstechnischen Massnahmen zur ständigen Aufrechterhaltung der elektrischen Energie- und Leistungsbilanz im Elektrizitätssystem; dazu gehören insbesondere Fahrplanmanagement, Messdatenmanagement und Bilanzausgleichsmanagement;e.
		 Aufgehoben durch Ziff. I der V vom 11. Nov. 2015, mit Wirkung seit 1. Jan. 2016  (AS 2015 4789).
	 …f. Endverbraucher mit Grundversorgung: feste Endverbraucher und Endverbraucher, die auf den Netzzugang verzichten (Artikel 6 Absatz 1 StromVG).2 Zum Übertragungsnetz gehören insbesondere auch:a. Leitungen inklusive Tragwerke;b. Kuppeltransformatoren, Schaltanlagen, Mess-, Steuer- und Kommunikationseinrichtungen;c. gemeinsam mit anderen Netzebenen genutzte Anlagen, die mehrheitlich im Zusammenhang mit dem Übertragungsnetz genutzt werden oder ohne die das Übertragungsnetz nicht sicher oder nicht effizient betrieben werden kann;d.
		 Fassung gemäss Ziff. I der V vom 3. April 2019, in Kraft seit 1. Juni 2019  (AS 2019 1381).
	 Schaltfelder vor dem Transformator beim Übergang zu einer anderen Netzebene oder zu einem Kraftwerk, ausgenommen Schaltfelder beim Übergang zu einem Kernkraftwerk, soweit sie für die Sicherheit des Betriebs dieses Kernkraftwerks von Bedeutung sind.


### VwVG (SR 172.021)

#### Dritter Abschnitt: Das Beschwerdeverfahren im Allgemeinen (Auszug, 30 Art. total)

*[... 6 weitere Artikel ausgelassen ...]*

**art_47_a**
Art. 47a Eingefügt durch Anhang Ziff. 1 des Regierungs- und Verwaltungsorganisationsgesetzes vom 21. März 1997 (AS 1997 2022; BBl 1996 V 1). Aufgehoben durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005, mit Wirkung seit 1. Jan. 2007  (AS 2006 2197 1069; BBl 2001 4202).

**art_48**
Art. 48 Fassung gemäss Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).1 Zur Beschwerde ist berechtigt, wer:a. vor der Vorinstanz am Verfahren teilgenommen hat oder keine Möglichkeit zur Teilnahme erhalten hat;b. durch die angefochtene Verfügung besonders berührt ist; undc. ein schutzwürdiges Interesse an deren Aufhebung oder Änderung hat.2 Zur Beschwerde berechtigt sind ferner Personen, Organisationen und Behörden, denen ein anderes Bundesgesetz dieses Recht einräumt.

**art_49**
Art. 49Der Beschwerdeführer kann mit der Beschwerde rügen:a. Verletzung von Bundesrecht einschliesslich Überschreitung oder Missbrauch des Ermessens;b. unrichtige oder unvollständige Feststellung des rechtserheblichen Sachverhaltes;c. Unangemessenheit; die Rüge der Unangemessenheit ist unzulässig, wenn eine kantonale Behörde als Beschwerdeinstanz verfügt hat.

**art_50 ⬅ ZITIERT**
Art. 50 Fassung gemäss Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).1 Die Beschwerde ist innerhalb von 30 Tagen nach Eröffnung der Verfügung einzureichen.2 Gegen das unrechtmässige Verweigern oder Verzögern einer Verfügung kann jederzeit Beschwerde geführt werden.

**art_51**
Art. 51 Aufgehoben durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  mit Wirkung seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).

**art_52**
Art. 521 Die Beschwerdeschrift hat die Begehren, deren Begründung mit Angabe der Beweismittel und die Unterschrift des Beschwerdeführers oder seines Vertreters zu enthalten; die Ausfertigung der angefochtenen Verfügung und die als Beweismittel angerufenen Urkunden sind beizulegen, soweit der Beschwerdeführer sie in Händen hat.2 Genügt die Beschwerde diesen Anforderungen nicht oder lassen die Begehren des Beschwerdeführers oder deren Begründung die nötige Klarheit vermissen und stellt sich die Beschwerde nicht als offensichtlich unzulässig heraus, so räumt die Beschwerdeinstanz dem Beschwerdeführer eine kurze Nachfrist zur Verbesserung ein.3 Sie verbindet diese Nachfrist mit der Androhung, nach unbenutztem Fristablauf auf Grund der Akten zu entscheiden oder, wenn Begehren, Begründung oder Unterschrift fehlen, auf die Beschwerde nicht einzutreten.

**art_53**
Art. 53Erfordert es der aussergewöhnliche Umfang oder die besondere Schwierigkeit einer Beschwerdesache, so gestattet die Beschwerdeinstanz dem Beschwerdeführer, der darum in seiner sonst ordnungsgemäss eingereichten Beschwerde nachsucht, deren Begründung innert einer angemessenen Nachfrist zu ergänzen; in diesem Falle findet Artikel 32 Absatz 2 keine Anwendung.

*[... 18 weitere Artikel bis Ende des Abschnitts ...]*

#### Zweiter Abschnitt: Allgemeine Verfahrensgrundsätze (Auszug, 45 Art. total)

*[... 6 weitere Artikel ausgelassen ...]*

**art_11_a**
Art. 11a Eingefügt durch Anhang Ziff. 3 des BG vom 4. Okt. 1991, in Kraft seit 15. Febr. 1992  (AS 1992 288 337 Art. 2 Abs. 1 Bst. b; BBl 1991 II 465).1 Treten in einer Sache mehr als 20 Parteien mit kollektiven oder individuellen Eingaben auf, um gleiche Interessen wahrzunehmen, so kann die Behörde verlangen, dass sie für das Verfahren einen oder mehrere Vertreter bestellen.2 Kommen sie dieser Aufforderung nicht innert angemessener Frist nach, so bezeichnet die Behörde einen oder mehrere Vertreter.3 Die Bestimmungen über die Parteientschädigung im Beschwerdeverfahren sind auf die Kosten der Vertretung sinngemäss anwendbar. Die Partei, gegen deren Vorhaben sich die Eingaben richten, hat auf Anordnung der Behörde die Kosten der amtlichen Vertretung vorzuschiessen.

**art_11_b**
Art. 11b Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).1 Parteien, die in einem Verfahren Begehren stellen, haben der Behörde ihren Wohnsitz oder Sitz anzugeben. Wenn sie im Ausland wohnen, haben sie in der Schweiz ein Zustellungsdomizil zu bezeichnen, es sei denn, das Völkerrecht oder die zuständige ausländische Stelle gestatte der Behörde, Schriftstücke im betreffenden Staat direkt zuzustellen. Fassung des zweiten Satzes gemäss Anhang Ziff. 1 des BB vom 28. Sept. 2018 über die Genehmigung und die Umsetzung des Übereinkommens Nr. 94 des Europarates über die Zustellung von Schriftstücken in Verwaltungssachen im Ausland, in Kraft seit  1. April 2019 (AS 2019 975; BBl 2017 5947).2 Die Parteien können überdies eine elektronische Zustelladresse angeben und ihr Einverständnis erklären, dass Zustellungen auf dem elektronischen Weg erfolgen. Der Bundesrat kann vorsehen, dass für elektronische Zustellungen weitere Angaben der Parteien notwendig sind.

**art_12**
Art. 12Die Behörde stellt den Sachverhalt von Amtes wegen fest und bedient sich nötigenfalls folgender Beweismittel:a. Urkunden;b. Auskünfte der Parteien;c. Auskünfte oder Zeugnis von Drittpersonen;d. Augenschein;e. Gutachten von Sachverständigen.

**art_13 ⬅ ZITIERT**
Art. 131 Die Parteien sind verpflichtet, an der Feststellung des Sachverhaltes mitzuwirken:a. in einem Verfahren, das sie durch ihr Begehren einleiten;b. in einem anderen Verfahren, soweit sie darin selbständige Begehren stellen;c. soweit ihnen nach einem anderen Bundesgesetz eine weitergehende Auskunfts- oder Offenbarungspflicht obliegt.1bis Die Mitwirkungspflicht erstreckt sich nicht auf die Herausgabe von Gegenständen und Unterlagen aus dem Verkehr einer Partei mit ihrem Anwalt, wenn dieser nach dem Anwaltsgesetz vom 23. Juni 2000 SR 935.61 zur Vertretung vor schweizerischen Gerichten berechtigt ist. Eingefügt durch Ziff. I 2 des BG vom 28. Sept. 2012 über die Anpassung von verfahrens-rechtlichen Bestimmungen zum anwaltlichen Berufsgeheimnis, in Kraft seit 1. Mai 2013 (AS 2013 847; BBl 2011 8181).2 Die Behörde braucht auf Begehren im Sinne von Absatz 1 Buchstabe a oder b nicht einzutreten, wenn die Parteien die notwendige und zumutbare Mitwirkung verweigern.

**art_14**
Art. 141 Lässt sich ein Sachverhalt auf andere Weise nicht hinreichend abklären, so können folgende Behörden die Einvernahme von Zeugen anordnen:a. der Bundesrat und seine Departemente;b. das Bundesamt für Justiz Bezeichnung gemäss nicht veröffentlichtem BRB vom 19. Dez. 1997. des Eidgenössischen Justiz- und Polizeidepartements;c. Fassung gemäss Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202). das Bundesverwaltungsgericht;d. Eingefügt durch Anhang Ziff. 2 des Kartellgesetzes vom 6. Okt. 1995, in Kraft seit  1. Juli 1996 (AS 1996 546; BBl 1995 I 468). die Wettbewerbsbehörden im Sinne des Kartellgesetzes vom 6. Oktober 1995 SR 251;e. Eingefügt durch Anhang Ziff. 2 des Finanzmarktaufsichtsgesetzes vom 22. Juni 2007,  in Kraft seit 1. Jan. 2009 (AS 2008 5207; BBl 2006 2829). die Eidgenössische Finanzmarktaufsicht;f. Eingefügt durch Anhang Ziff. 1 des BG vom 20. Juni 2014 (Bündelung der Aufsicht über Revisionsunternehmen und Prüfgesellschaften), in Kraft seit 1. Jan. 2015 (AS 2014 4073;  BBl 2013 6857). die Eidgenössische Revisionsaufsichtsbehörde;g. Eingefügt durch Anhang Ziff. 1 des BG vom 30. Sept. 2016, in Kraft seit 1. Jan. 2018  (AS 2017 3575; BBl 2015 2615). die Eidgenössische Steuerverwaltung;h. Eingefügt durch Anhang Ziff. 1 des BG vom 27. Sept. 2019, in Kraft seit 1. April 2020  (AS 2020 1003; BBl 2018 591). die Eidgenössische Schiedskommission für die Verwertung von Urheberrechten und verwandten Schutzrechten.2 Die Behörden im Sinne von Absatz 1 Buchstaben a, b, d–f und h beauftragen mit der Zeugeneinvernahme einen dafür geeigneten Angestellten. Fassung gemäss Anhang Ziff. 1 des BG vom 27. Sept. 2019, in Kraft seit 1. April 2020  (AS 2020 1003; BBl 2018 591).3 Die Behörden im Sinne von Absatz 1 Buchstabe a können Personen ausserhalb einer Behörde, die mit einer amtlichen Untersuchung beauftragt sind, zur Zeugeneinvernahme ermächtigen.

**art_15**
Art. 15Jedermann ist zur Ablegung des Zeugnisses verpflichtet.

**art_16**
Art. 161 Das Recht der Zeugnisverweigerung bestimmt sich nach Artikel 42 Absätze 1 und 3 des Bundesgesetzes vom 4. Dezember 1947 SR 273 über den Bundeszivilprozess (BZP).1bis Der Mediator ist berechtigt, über Tatsachen, die er bei seiner Tätigkeit nach Artikel 33b wahrgenommen hat, das Zeugnis zu verweigern. Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005, in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).2 Der Träger eines Berufs- oder Geschäftsgeheimnisses im Sinne von Artikel 42 Absatz 2 BZP kann das Zeugnis verweigern, soweit ihn nicht ein anderes Bundesgesetz zum Zeugnis verpflichtet.3 … Aufgehoben durch Ziff. I 1 des BG vom 23. Juni 2000 über die Anpassung der Bundesgesetzgebung an die Gewährleistung des Redaktionsgeheimnisses, mit Wirkung seit  1. Febr. 2001 (AS 2001 118; BBl 1999 7966).

*[... 4 weitere Artikel ausgelassen ...]*

**art_21**
Art. 211 Schriftliche Eingaben müssen spätestens am letzten Tage der Frist der Behörde eingereicht oder zu deren Handen der schweizerischen Post Heute: der Schweizerischen Post (Post) oder einer schweizerischen diplomatischen oder konsularischen Vertretung übergeben werden.1bis Schriftliche Eingaben an das Eidgenössische Institut für geistiges Eigentum Bezeichnung gemäss nicht veröffentlichtem BRB vom 19. Dez. 1997. Diese Änd. ist im ganzen Erlass berücksichtigt. können nicht gültig bei einer schweizerischen diplomatischen oder konsularischen Vertretung vorgenommen werden. Eingefügt durch Ziff. II des BG vom 17. Dez. 1976 über die Änderung des BG betreffend die Erfindungspatente, in Kraft seit 1. Jan. 1978 (AS 1977 1997; BBl 1976 II 1).2 Gelangt die Partei rechtzeitig an eine unzuständige Behörde, so gilt die Frist als gewahrt.3 Die Frist für die Zahlung eines Vorschusses ist gewahrt, wenn der Betrag rechtzeitig zu Gunsten der Behörde der Schweizerischen Post übergeben oder einem Post- oder Bankkonto in der Schweiz belastet worden ist. Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).

**art_21_a**
Art. 21a Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005  (AS 2006 2197; BBl 2001 4202). Fassung gemäss Anhang Ziff. II 1 des BG vom  18. März 2016 über die elektronische Signatur, in Kraft seit 1. Jan. 2017 (AS 2016 4651; BBl 2014 1001).1 Eingaben können bei der Behörde elektronisch eingereicht werden.2 Die Eingabe ist von der Partei oder ihrem Vertreter mit einer qualifizierten elektronischen Signatur gemäss Bundesgesetz vom 18. März 2016 SR 943.03 über die elektronische Signatur zu versehen.3 Für die Wahrung einer Frist ist der Zeitpunkt massgebend, in dem die Quittung ausgestellt wird, die bestätigt, dass alle Schritte abgeschlossen sind, die auf der Seite der Partei oder ihres Vertreters für die Übermittlung notwendig sind.4 Der Bundesrat regelt:a. das Format der Eingabe und ihrer Beilagen;b. die Art und Weise der Übermittlung;c. die Voraussetzungen, unter denen bei technischen Problemen die Nachreichung von Dokumenten auf Papier verlangt werden kann.

**art_22**
Art. 221 Eine gesetzliche Frist kann nicht erstreckt werden.2 Eine behördlich angesetzte Frist kann aus zureichenden Gründen erstreckt werden, wenn die Partei vor Ablauf der Frist darum nachsucht.

**art_22_a ⬅ ZITIERT**
Art. 22a Eingefügt durch Anhang Ziff. 3 des BG vom 4. Okt. 1991, in Kraft seit 15. Febr. 1992  (AS 1992 288 337 Art. 2 Abs. 1 Bst. b; BBl 1991 II 465).1 Gesetzliche oder behördliche Fristen, die nach Tagen bestimmt sind, stehen still:a. vom siebten Tag vor Ostern bis und mit dem siebten Tag nach Ostern;b. vom 15. Juli bis und mit 15. August;c. Fassung gemäss Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202). vom 18. Dezember bis und mit dem 2. Januar.2 Absatz 1 gilt nicht in Verfahren betreffend:a. die aufschiebende Wirkung und andere vorsorgliche Massnahmen;b. die öffentlichen Beschaffungen. Eingefügt durch Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  (AS 2006 2197 1069; BBl 2001 4202).Fassung gemäss Anhang 7 Ziff. II 1 des BG vom 21. Juni 2019 über das öffentliche Beschaffungswesen, in Kraft seit 1. Jan. 2021  (AS 2020 641; BBl 2017 1851).

**art_23**
Art. 23Die Behörde, die eine Frist ansetzt, droht gleichzeitig die Folgen der Versäumnis an; im Versäumnisfalle treten nur die angedrohten Folgen ein.

**art_24**
Art. 241 Ist der Gesuchsteller oder sein Vertreter unverschuldeterweise abgehalten worden, binnen Frist zu handeln, so wird diese wieder hergestellt, sofern er unter Angabe des Grundes innert 30 Tagen nach Wegfall des Hindernisses darum ersucht und die versäumte Rechtshandlung nachholt; vorbehalten bleibt Artikel 32 Absatz 2. Fassung gemäss Anhang Ziff. 10 des Verwaltungsgerichtsgesetzes vom 17. Juni 2005,  in Kraft seit 1. Jan. 2007 (AS 2006 2197 1069; BBl 2001 4202).2 Absatz 1 ist nicht anwendbar auf Fristen, die in Patentsachen gegenüber dem Eidgenössischen Institut für geistiges Eigentum zu wahren sind. Eingefügt durch Ziff. II des BG vom 17. Dez. 1976 über die Änderung des BG betreffend die Erfindungspatente, in Kraft seit 1. Jan. 1978 (AS 1977 1997; BBl 1976 II 1).

**art_25**
Art. 251 Die in der Sache zuständige Behörde kann über den Bestand, den Nichtbestand oder den Umfang öffentlichrechtlicher Rechte oder Pflichten von Amtes wegen oder auf Begehren eine Feststellungsverfügung treffen.2 Dem Begehren um eine Feststellungsverfügung ist zu entsprechen, wenn der Gesuchsteller ein schutzwürdiges Interesse nachweist.3 Keiner Partei dürfen daraus Nachteile erwachsen, dass sie im berechtigten Vertrauen auf eine Feststellungsverfügung gehandelt hat.

*[... 22 weitere Artikel bis Ende des Abschnitts ...]*


---

## Zu prüfende Fragen und System-Antworten


### CL-NETZ-02: Wie setzt sich mein Stromtarif in der Grundversorgung juristisch zusammen, und in welchen Absätzen der StromVV ist der maximal zulässige "angemessene Gewinn" des lokalen Netzbetreibers gedeckelt?

**Abgerufene Normen:** StromVG Art. 6 Abs. 3, StromVG Art. 15 Abs. 1, StromVV Art. 13 Abs. 2, StromVV Art. 13 Abs. 3 Bst. a, StromVV Art. 13 Abs. 3 Bst. b, StromVV Art. 13 Abs. 3bis, StromVV Anhang 1, StromVV Art. 4 Abs. 1, StromVG Art. 6 Abs. 2

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Die Zusammensetzung des Stromtarifs in der Grundversorgung richtet sich nach Art. 6 Abs. 3 des Stromversorgungsgesetzes (StromVG), wonach Tarife nach Netznutzung, Energielieferung sowie Abgaben und Leistungen an Gemeinwesen aufzuschlüsseln sind. Der darin enthaltene angemessene Gewinn für den Netzbetrieb wird gemäss Art. 15 Abs. 1 StromVG als Bestandteil der anrechenbaren Kosten definiert und in Art. 13 der Stromversorgungsverordnung (StromVV) durch die kalkulatorische Verzinsung des eingesetzten Kapitals präzisiert.
UNTERSATZ (SUBSUMTION)
Die rechtliche Zusammensetzung erfolgt durch die Addition des Netznutzungstarifs (Kapital- und Betriebskosten des Netzes), des Energieliefertarifs (Gestehungskosten oder Markteinkauf), der Konzessionsabgaben und des gesetzlichen Netzzuschlags. Der maximal zulässige angemessene Gewinn des Netzbetreibers wird in Art. 13 StromVV wie folgt gedeckelt: Nach Abs. 3 Bst. b wird der Gewinn auf einen kalkulatorischen Zinssatz (WACC) begrenzt, der jährlich durch das UVEK (gemäss Abs. 3bis) nach der Methode in Anhang 1 festgelegt wird. Die Kapitalbasis für diesen Gewinn ist gemäss Abs. 3 Bst. a auf das betriebsnotwendige Vermögen beschränkt, wobei die Bewertung nach Abs. 2 grundsätzlich zu Anschaffungs- oder Herstellkosten (Restwerten) zu erfolgen hat, was eine Gewinnmaximierung durch Überbewertung ausschliesst. Für den Energietarif wird der Gewinn durch Art. 4 Abs. 1 StromVV auf die Gestehungskosten einer effizienten Produktion begrenzt.
RECHTSFOLGE (KONKLUSION)
Der lokale Netzbetreiber darf in der Grundversorgung keinen freien Marktpreis verlangen, sondern ist an einen kostenorientierten Tarif gebunden. Der Gewinn ist zwingend auf die vom UVEK festgelegte kalkulatorische Verzinsung (WACC) des betriebsnotwendigen Kapitals sowie auf effiziente Gestehungskosten bei der Energie limitiert.
SCHRANKEN
Art. 6 Abs. 2 StromVG – Gilt nur für feste Endverbraucher (Haushalte/KMU < 100 MWh). – in_kraft
Art. 13 Abs. 2 StromVV – Verzinsung nur auf Basis der historischen Anschaffungskosten (keine Wiederbeschaffungswerte). – in_kraft
Anhang 1 StromVV – Fixes Verhältnis von Eigen- zu Fremdkapital (40/60) bei der Gewinnberechnung. – in_kraft

---


### CL-NETZ-04: Welche Fristen und genauen Instanzenwege gemäss StromVG und VwVG muss ich als Privatperson einhalten, um eine unangekündigte Tariferhöhung meines Stromanbieters bei der Eidgenössischen Elektrizitätskommission (ElCom) anzufechten?

**Abgerufene Normen:** StromVG Art. 6 Abs. 3, StromVV Art. 10, StromVG Art. 22 Abs. 2 Bst. a, StromVG Art. 23, VwVG Art. 50 Abs. 1, VwVG Art. 13, StromVG Art. 22 Abs. 2, VwVG Art. 22a

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Gemäss Art. 6 Abs. 3 StromVG (SR 734.7) müssen Elektrizitätstarife für mindestens ein Jahr fest sein. Nach Art. 10 StromVV (SR 734.71) müssen Netzbetreiber die Netznutzungs- und Elektrizitätstarife für das folgende Jahr bis spätestens am 31. August veröffentlichen. Im Streitfall über Tarife entscheidet die Eidgenössische Elektrizitätskommission (ElCom) gemäss Art. 22 Abs. 2 Bst. a StromVG. Gegen Verfügungen der ElCom kann nach Art. 23 StromVG beim Bundesverwaltungsgericht Beschwerde geführt werden. Die Beschwerdefrist beträgt gemäss Art. 50 Abs. 1 VwVG (SR 172.021) 30 Tage nach Eröffnung der Verfügung.
UNTERSATZ (SUBSUMTION)
Eine unangekündigte oder unterjährige Tariferhöhung des Stromanbieters steht im Widerspruch zur gesetzlich geforderten Tarifstabilität von einem Jahr (Art. 6 Abs. 3 StromVG) und verletzt die Publikationspflicht bis zum 31. August des Vorjahres (Art. 10 StromVV). Da die Stromrechnung selbst keine anfechtbare Verfügung ist, muss die betroffene Privatperson bei der ElCom ein Gesuch um Erlass einer anfechtbaren Verfügung (Verfügungsgesuch) stellen (Art. 13 VwVG). Nach Erlass dieses Entscheids durch die ElCom muss die betroffene Person binnen 30 Tagen Beschwerde beim Bundesverwaltungsgericht einreichen.
RECHTSFOLGE (KONKLUSION)
Die Privatperson kann die unangekündigte Tariferhöhung auf dem Rechtsweg unterbinden. Der Instanzenweg führt über ein Verfügungsgesuch an die ElCom und anschliessend mittels Beschwerde an das Bundesverwaltungsgericht.
SCHRANKEN
Art. 22 Abs. 2 StromVG – Die Zuständigkeit der ElCom umfasst keine Abgaben und Leistungen an Gemeinwesen (z.B. Konzessionsgebühren). – in_kraft
Art. 13 VwVG – Verfügungszwang: Eine Stromrechnung kann nicht direkt angefochten werden; es muss erst eine Verfügung der ElCom verlangt werden. – in_kraft
Art. 22a VwVG – Gerichtsferien: Gesetzliche Fristen stehen vom 15. Juli bis 15. August sowie über Weihnachten und Ostern still. – in_kraft

---


### CL-NETZ-05: Ab welchem exakten Punkt auf meinem Grundstück endet laut Definition im StromVG der "Netzanschlusspunkt" des Netzbetreibers, und ab wo beginnt zwingend meine eigene private Haftung für Leitungen nach Elektrizitätsgesetz (EleG)?

**Abgerufene Normen:** EleG Art. 27 Abs. 1, EleG Art. 14, NIV Art. 2 Abs. 2, StromVV Art. 2 Abs. 1 Bst. c, NIV Art. 5, EleG Art. 29, EnG Art. 17

**System-Antwort (raw_output):**
OBERSATZ (NORM)
Die rechtliche Abgrenzung zwischen dem Verteilnetz und der privaten Sphäre sowie die damit verbundene Haftung ergeben sich aus dem Zusammenspiel von EleG, StromVV und NIV. Gemäss Art. 27 Abs. 1 EleG haftet der Betriebsinhaber einer elektrischen Anlage für Schäden, die durch den Betrieb entstehen (Kausalhaftung). Als Hausinstallationen gelten gemäss Art. 14 EleG elektrische Einrichtungen in Häusern und Nebengebäuden. Die technische Grenzstelle wird in Art. 2 Abs. 2 NIV präzisiert: Sie liegt an den Eingangsklemmen am Anschlussüberstromunterbrecher. Ergänzend definiert Art. 2 Abs. 1 Bst. c StromVV den Ausspeisepunkt (Netzanschlusspunkt) als den Punkt, an dem der Energiefluss erfasst und gezählt wird.
UNTERSATZ (SUBSUMTION)
Die technische Grenzstelle zwischen der Anschlussleitung des Netzbetreibers und der privaten Hausinstallation befindet sich an den Eingangsklemmen des Anschlussüberstromunterbrechers (üblicherweise im Hausanschlusskasten). Bis zu diesen Klemmen liegt die Verantwortung und Haftung beim Netzbetreiber als Betriebsinhaber des Netzes. Ab den Eingangsklemmen (einschliesslich des Überstromunterbrechers selbst) wird der Grundeigentümer zum Betriebsinhaber der Anlage im Sinne von Art. 27 EleG. Er übernimmt damit die gesetzliche Pflicht gemäss Art. 5 NIV, für den sicheren Unterhalt der Installation zu sorgen und haftet für Mängel, die in diesem Bereich entstehen.
RECHTSFOLGE (KONKLUSION)
Die private Haftung beginnt zwingend an den Eingangsklemmen des Anschlussüberstromunterbrechers. Ab diesem exakten Punkt endet die Zuständigkeit des Netzbetreibers, und der Eigentümer trägt die volle Verantwortung für die Sicherheit der Anlage sowie die Kausalhaftung nach Art. 27 EleG für daraus resultierende Schäden.
SCHRANKEN
Art. 29 EleG – Bei Sachschäden durch Brand gilt die mildere Verschuldenshaftung nach OR statt der Kausalhaftung. – in_kraft
Art. 27 Abs. 1 EleG – Haftungsbefreiung bei Nachweis von höherer Gewalt, Verschulden Dritter oder grobem Selbstverschulden. – in_kraft
Art. 17 EnG – Beim Zusammenschluss zum Eigenverbrauch (ZEV) verschiebt sich die Verantwortung für die interne Verteilung vollständig auf den Arealinhaber. – in_kraft

---


## Hinweis: Nicht gefundene Artikel

- StromVV eId=art_10: Artikel nicht gefunden im XML


**StromVV Art. 10** wurde per 1. Jan. 2025 **aufgehoben** (Ziff. I der V vom 20. Nov. 2024). Das RAG-System hat einen nicht mehr gültigen Artikel zitiert.
