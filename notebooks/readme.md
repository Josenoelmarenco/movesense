# Python työkirjat (Notebooks)

Tästä kansiosta löytyy Python työkirjoja (Notebooks) kerätyn datan lukemiseen ja analysoimiseen.

## Movesense Notebooks

Esimerkki notebookit, jotka käyttävät Movesense kirjastoa.

#### Python versio: 3.11 tai uudempi

### [Movesense Scanner Notebook](./movesense_scanner.ipynb)

Skannaa lähellä olevat Bluetooth laitteet ja etsii Movesense sensorin sarjanumeron loppuosan perusteella.

Sarjanumeron loppuosa löytyy Movesensen takaosasta QR-koodin oikealta puolelta.

### [Movesense Datastream Notebook](./movesense_datastream.ipynb)

Esimerkki datan tilauksesta Movesense kirjastolla.

Vaatii Movesensen osoitteen (UUID:n Mac:lla), jonka saa Movesense Scanner Notebookista.

### [Movesense Two Devices Notebook](./movesense_two_devices.ipynb)

Esimerkki datan tilaukselta kahdesta sensorista Movesense kirjastolla. 
Tämä toiminto ei ole rajoitettu kahteen kahteen sensoriin, joten voit lisätä lisää laitteita tarvittaessa.

Vaatii molempien Movesensen osoitteet (UUID:t Mac:lla), jotka saa Movesense Scanner Notebookista.