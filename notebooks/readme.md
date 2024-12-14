# Python työkirjat (Notebooks)

Tästä kansiosta löytyy Python työkirjoja (Notebooks) kerätyn datan lukemiseen ja analysoimiseen.

## Movesense työkirjat (Notebooks)

Esimerkki notebookit, jotka käyttävät [`movesense`](./movesense.py) kirjastoa.

#### Python versio: 3.11 tai uudempi

### [Movesense Scanner](./movesense_scanner.ipynb)

Skannaa lähellä olevat Bluetooth laitteet ja etsii Movesense sensorin sarjanumeron loppuosan perusteella.

Sarjanumeron loppuosa löytyy Movesensen takaosasta QR-koodin oikealta puolelta.

### [Movesense Datastream](./movesense_datastream.ipynb)

Perusesimerkki datan lukemisesta `movesense` kirjastolla.

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Datastream IMU](./movesense_datastream_imu.ipynb)

Paranneltu versio Movesense IMU-anturin (inertial measurement unit) datan lukemisesta `movesense` kirjastolla. Huomaa, että datan luku ja tallennus toimii luotettavasti vain `samplerate = 52` asti. Tätä nopeammilla taajuuksilla (`samplerate = 104` tai `208`) toimii myös, mutta erityisesti gyroskooppidatassa on välillä puuttuvia tai virheellisiä arvoja. Näiden käsittely vaatii mahdollisesti signaalinkäsittelyä.

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense IMU6 luotettavuus](./movesense_imu6_luotettavuus.ipynb)

Tässä työkirjassa tutkitaan miten `samplerate` vaikuttaa datan luotettavuuteen. Kyykkymittaus on tehty kolmella eri asetuksella `52`, `104` ja `208`.
Tuloksista huomataan, että nopeammilla taajuuksilla (`samplerate = 104` tai `208`) erityisesti gyroskooppidatassa on joko puuttuvia tai virheellisiä arvoja.

Käyttää `data` kansiossa olevia esimerkkejä.

### [Movesense Datastream ECG](./movesense_datastream_ecg.ipynb)

Esimerkki Movesense EKG-anturin datan lukemisesta `movesense` kirjastolla. Testattu eri näytteenottotaajuksilla (`samplerate = 125`, `250` tai `500`) ja todettu toimivaksi. Huom! Jos Movesense-anturin teksti on kiinnitetty niin, että teksti on oikeinpäin luettaessa edestä, EKG-signaali on nurinpäin, eli elektrodien polariteetti on toisinpäin kuin normaalisti EKG:n I-kytkennässä. Asian voi korjata kiinnittämällä anturi teksti ylösalaisin tai koodissa vaihtamalla signaalin etumerkki. 

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Datastream HR](./movesense_datastream_hr.ipynb)

Esimerkki Movesense sykeanturin datan lukemisesta `movesense` kirjastolla. Dataa kerätään sitä mukaa kun anturi tunnistaa EKG-signaalista sydämen sykkeen ja pystyy laskemaan siitä RR-piikkien välisen intervallin. Tallentaa sekä keskiarvoistetun sydämen lyöntitaajuuden (BPM, laskettu keskiarvoistetusta RR-intervalleista) sekä PPI-arvon millisekunteina. 

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Two Devices](./movesense_two_devices.ipynb)

Esimerkki datan tilaukselta kahdesta sensorista Movesense kirjastolla. 
Tämä toiminto ei ole rajoitettu kahteen sensoriin, joten voit lisätä lisää laitteita tarvittaessa.

Vaatii molempien Movesensen osoitteet (UUID:t Mac:lla), jotka saa Movesense Scanner Notebookista.