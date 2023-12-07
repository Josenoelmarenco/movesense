# Movesense sovellukset

Tästä kansiosta löytyy Movesense sovellusten lähdekoodit, Movesense laite kirjasto ja DFU tiedostot sovellusten asentamiseen.

## Resurssit

[Movesense laite kirjasto](https://bitbucket.org/toom-as/movesense-device-lib/src/master/)

[Movesense Dokumentaatio](https://www.movesense.com/docs/esw/getting_started/)

[Esimerkki GATT Sensordata App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/gatt_sensordata_app/)

[Esimerkki Movement Wakeup App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/movement_wakeup_app/)

[Esimerrki HR Wakeup App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/hr_wakeup_app/)

[Esimerrki Standard App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/ble_std_services/)

[Movesense Developer Workshop April 21, 2021](https://youtu.be/GGMXJ8FWMSw?si=LZ_et11iBDAVAcSi)

## Rakennusohjeet

Ohjeet Movesense-sovelluksen rakentamiseen.

### Ohjelmistovaatumukset

The following tools are required to build the application
- [Docker Desktop](https://docs.docker.com/desktop/)
- [Movesense laite kirjasto](https://bitbucket.org/toom-as/movesense-device-lib/src/master/)

### Rakennus komennot

Vedä Movesense rakennusympäristö kontti

> `docker pull movesense/sensor-build-env:latest`

Kloonaa tämä arkisto

> `git clone git@gitlab.metropolia.fi:tommiluk/hyte-projekti-1.git`

Siirry movesense-app-kansioon

> `cd hyte-projekti-1/movesense-app`

Kloonaa Movesense laitekirjasto

> `git clone git@bitbucket.org:toom-as/movesense-device-lib.git`

Käynnistä movesense build env -kontti terminaalissa

Linux/Mac

> `docker run -it --rm -v `pwd`:/movesense:delegated movesense/sensor-build-env:latest`

Windows

> `docker run -it --rm -v c:/Path/To/hyte-projekti-1/movesense-app:/movesense:delegated movesense/sensor-build-env:latest`

Luo _build-kansio siirry siihen

> `mkdir _build`
>
> `cd _build`

Suorita CMake (täytyy tehdä vain kerran, ellei projektiin lisätä uusia tiedostoja)

> `cmake -G Ninja -DMOVESENSE_CORE_LIBRARY=../movesense-device-lib/MovesenseCoreLib/ -DCMAKE_TOOLCHAIN_FILE=../movesense-device-lib/MovesenseCoreLib/toolchain/gcc-nrf52.cmake <sovellus kansio>`

Luodaksesi julkaisuversion

> `cmake -G Ninja -DMOVESENSE_CORE_LIBRARY=../movesense-device-lib/MovesenseCoreLib/ -DCMAKE_TOOLCHAIN_FILE=../movesense-device-lib/MovesenseCoreLib/toolchain/gcc-nrf52.cmake -DCMAKE_BUILD_TYPE=Release <sovellus kansio>`

Suorita ninja komento rakentaaksesi sovelluksen
> `ninja pkgs`

DFU tiedostot löytyvät nimillä:
- Movesense_dfu.zip
- Movesense_dfu_w_bootloader.zip