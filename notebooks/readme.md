# Python työkirjat (Notebooks)

Tästä kansiosta löytyy Python työkirjoja (Notebooks) kerätyn datan lukemiseen ja analysoimiseen.

## Movesense Notebooks

Esimerkki notebookit, jotka käyttävät `movesense` kirjastoa.

#### Python versio: 3.11 tai uudempi

### [Movesense Scanner Notebook](./movesense_scanner.ipynb)

Skannaa lähellä olevat Bluetooth laitteet ja etsii Movesense sensorin sarjanumeron loppuosan perusteella.

Sarjanumeron loppuosa löytyy Movesensen takaosasta QR-koodin oikealta puolelta.

### [Movesense Datastream Notebook](./movesense_datastream.ipynb)

Perusesimerkki datan lukemisesta `movesense` kirjastolla.

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Datastream IMU Notebook](./movesense_datastream_imu.ipynb)

Paranneltu versio Movesense IMU-anturin (inertial measurement unit) datan lukemisesta `movesense` kirjastolla. Huomaa, että datan luku ja tallennus toimii luotettavasti vain `samplerate = 52` asti. Tätä nopeammilla taajuuksilla (`samplerate = 104` tai `208`) toimii myös, mutta erityisesti gyroskooppidatassa on välillä puuttuvia tai virheellisiä arvoja. Näiden käsittely vaatii mahdollisesti signaalinkäsittelyä.

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Datastream ECG Notebook](./movesense_datastream_ecg.ipynb)

Esimerkki Movesense EKG-anturin datan lukemisesta `movesense` kirjastolla. Testattu eri näytteenottotaajuksilla (`samplerate = 125`, `250` tai `500`) ja todettu toimivaksi. Huom! Jos Movesense-anturin teksti on kiinnitetty niin, että teksti on oikeinpäin luettaessa edestä, EKG-signaali on nurinpäin, eli elektrodien polariteetti on toisinpäin kuin normaalisti EKG:n I-kytkennässä. Asian voi korjata kiinnittämällä anturi teksti ylösalaisin tai koodissa vaihtamalla signaalin etumerkki. 

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Datastream HR Notebook](./movesense_datastream_hr.ipynb)

Esimerkki Movesense sykeanturin datan lukemisesta `movesense` kirjastolla. Dataa kerätään sitä mukaa kun anturi tunnistaa EKG-signaalista sydämen sykkeen ja pystyy laskemaan siitä RR-piikkien välisen intervallin. Tallentaa sekä keskiarvoistetun sydämen lyöntitaajuuden (BPM, laskettu keskiarvoistetusta RR-intervalleista) sekä PPI-arvon millisekunteina. 

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Two Devices Notebook](./movesense_two_devices.ipynb)

Esimerkki datan tilaukselta kahdesta sensorista Movesense kirjastolla. 
Tämä toiminto ei ole rajoitettu kahteen kahteen sensoriin, joten voit lisätä lisää laitteita tarvittaessa.

Vaatii molempien Movesensen osoitteet (UUID:t Mac:lla), jotka saa Movesense Scanner Notebookista.